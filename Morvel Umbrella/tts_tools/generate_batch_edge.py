import re
import time
import asyncio
import pathlib
import argparse
import edge_tts
from mutagen.mp3 import MP3

DEFAULT_VOICE = "en-US-AndrewNeural"


def parse_srt_time(ts: str) -> float:
    h, m, rest = ts.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def format_srt_time(sec: float) -> str:
    total_ms = int(round(max(0.0, sec) * 1000))
    ms = total_ms % 1000
    total_s = total_ms // 1000
    s = total_s % 60
    total_m = total_s // 60
    m = total_m % 60
    h = total_m // 60
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def format_hms(sec: float) -> str:
    total_s = int(round(max(0.0, sec)))
    s = total_s % 60
    total_m = total_s // 60
    m = total_m % 60
    h = total_m // 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def parse_srt_cues(srt_text: str):
    cues = []
    blocks = re.split(r"\r?\n\r?\n+", srt_text.strip())
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 3:
            continue
        m = re.match(r"^(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})$", lines[1])
        if not m:
            continue
        start = parse_srt_time(m.group(1))
        end = parse_srt_time(m.group(2))
        text = " ".join(lines[2:])
        cues.append((start, end, text))
    return cues


def strip_id3(data: bytes) -> bytes:
    """Strip leading ID3v2 tag if present for clean raw MP3 frame concatenation."""
    if data[:3] == b"ID3" and len(data) >= 10:
        size = (
            ((data[6] & 0x7F) << 21)
            | ((data[7] & 0x7F) << 14)
            | ((data[8] & 0x7F) << 7)
            | (data[9] & 0x7F)
        )
        return data[10 + size :]
    return data


async def synthesize_part(
    part_path: pathlib.Path,
    mp3_path: pathlib.Path,
    srt_path: pathlib.Path,
    voice: str,
    sem: asyncio.Semaphore,
):
    text = part_path.read_text(encoding="utf-8")
    async with sem:
        for attempt in range(1, 4):
            t0 = time.time()
            try:
                print(f"[START] {part_path.name} (attempt {attempt}, {len(text)} chars)", flush=True)
                comm = edge_tts.Communicate(text, voice=voice, boundary="SentenceBoundary")
                submaker = edge_tts.SubMaker()
                audio_chunks = bytearray()
                async for chunk in comm.stream():
                    ctype = chunk["type"]
                    if ctype == "audio":
                        audio_chunks.extend(chunk["data"])
                    elif ctype in ("WordBoundary", "SentenceBoundary"):
                        submaker.feed(chunk)

                if not audio_chunks:
                    raise RuntimeError("No audio data received")

                mp3_path.write_bytes(bytes(audio_chunks))
                srt_content = submaker.get_srt()
                srt_path.write_text(srt_content, encoding="utf-8")

                dur = MP3(str(mp3_path)).info.length
                size_mb = mp3_path.stat().st_size / (1024 * 1024)
                print(
                    f"[DONE]  {mp3_path.name} -> {size_mb:.2f} MB | {dur/60:.2f} min | {time.time()-t0:.1f}s",
                    flush=True,
                )
                return
            except Exception as e:
                print(f"[WARN]  {part_path.name} attempt {attempt} failed: {e}", flush=True)
                if attempt == 3:
                    raise
                await asyncio.sleep(3 * attempt)


async def run_batch(input_dir: pathlib.Path, output_dir: pathlib.Path, voice: str, concurrency: int, cleanup_parts: bool = False):
    output_dir.mkdir(parents=True, exist_ok=True)
    batch_name = input_dir.name

    part_re = re.compile(r"(?:_Part-|part\s+)(\d+)\.txt$", re.IGNORECASE)
    part_files = sorted(
        [p for p in input_dir.iterdir() if p.is_file() and part_re.search(p.name)],
        key=lambda p: int(part_re.search(p.name).group(1)),
    )
    if not part_files:
        raise FileNotFoundError(f"No part .txt files found in {input_dir}")

    print(f"Batch: {batch_name} | Parts: {len(part_files)} | Voice: {voice}", flush=True)
    print(f"Output dir: {output_dir}", flush=True)

    sem = asyncio.Semaphore(concurrency)
    part_outputs = []
    tasks = []
    for p in part_files:
        stem = p.stem
        mp3_out = output_dir / f"{stem}.mp3"
        srt_out = output_dir / f"{stem}.srt"
        part_outputs.append((p, mp3_out, srt_out))
        tasks.append(synthesize_part(p, mp3_out, srt_out, voice, sem))

    t_all = time.time()
    await asyncio.gather(*tasks)

    # Merge MP3s and SRTs sequentially
    merged_mp3 = output_dir / f"{batch_name}.mp3"
    merged_srt = output_dir / f"{batch_name}.srt"
    merged_txt = output_dir / f"{batch_name}_transcript.txt"

    merged_audio = bytearray()
    merged_cues = []
    transcript_lines = []
    cue_idx = 1
    offset = 0.0

    for idx, (src_txt, mp3_out, srt_out) in enumerate(part_outputs):
        raw_mp3 = mp3_out.read_bytes()
        merged_audio.extend(raw_mp3 if idx == 0 else strip_id3(raw_mp3))

        dur = MP3(str(mp3_out)).info.length
        cues = parse_srt_cues(srt_out.read_text(encoding="utf-8"))
        for s, e, txt in cues:
            ns, ne = s + offset, e + offset
            merged_cues.append(f"{cue_idx}\n{format_srt_time(ns)} --> {format_srt_time(ne)}\n{txt}\n")
            transcript_lines.append(f"[{format_hms(ns)}] {txt}")
            cue_idx += 1

        print(f"[MERGE] {mp3_out.name}: +{dur:.2f}s (cues: {len(cues)}, offset -> {offset + dur:.2f}s)", flush=True)
        offset += dur

    merged_mp3.write_bytes(bytes(merged_audio))
    merged_srt.write_text("\n".join(merged_cues), encoding="utf-8")
    merged_txt.write_text("\n".join(transcript_lines) + "\n", encoding="utf-8")

    if cleanup_parts:
        for _, mp3_out, srt_out in part_outputs:
            mp3_out.unlink(missing_ok=True)
            srt_out.unlink(missing_ok=True)
        print("[CLEANUP] Removed intermediate part .mp3 and .srt files", flush=True)

    final_info = MP3(str(merged_mp3)).info
    final_mb = merged_mp3.stat().st_size / (1024 * 1024)
    print("\n=== BATCH COMPLETE ===", flush=True)
    print(f"Merged MP3: {merged_mp3} ({final_mb:.2f} MB, {final_info.length/60:.2f} min / {format_hms(final_info.length)})", flush=True)
    print(f"Merged SRT: {merged_srt} ({cue_idx - 1} cues)", flush=True)
    print(f"Transcript: {merged_txt}", flush=True)
    print(f"Total elapsed: {time.time() - t_all:.1f}s", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--voice", default=DEFAULT_VOICE)
    parser.add_argument("--concurrency", type=int, default=3)
    parser.add_argument("--cleanup-parts", action="store_true")
    args = parser.parse_args()

    asyncio.run(
        run_batch(
            pathlib.Path(args.input_dir),
            pathlib.Path(args.output_dir),
            args.voice,
            args.concurrency,
            args.cleanup_parts,
        )
    )


if __name__ == "__main__":
    main()
