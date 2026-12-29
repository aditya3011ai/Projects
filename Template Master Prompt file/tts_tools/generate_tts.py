import sys
import time
import pathlib
import argparse
import numpy as np
import soundfile as sf

INPUT_FILE = pathlib.Path(r"c:\Users\pc\Documents\Projects\Superman\Story\ch 1-10\ch 1-10_Part-1.txt")
OUTPUT_DIR = pathlib.Path(r"c:\Users\pc\Documents\Projects\Superman\Story\ch 1-10\tts_samples")
MODELS_DIR = pathlib.Path(r"c:\Users\pc\Documents\Projects\Superman\tts_tools\models")


def generate_edge(text: str, voice: str = "en-US-AndrewNeural", out_path: pathlib.Path | None = None):
    import asyncio
    import edge_tts

    out_path = out_path or (OUTPUT_DIR / f"ch1-10_Part-1_EdgeTTS_{voice}.mp3")
    t0 = time.time()

    async def _run():
        comm = edge_tts.Communicate(text, voice=voice, rate="+0%", pitch="+0Hz")
        await comm.save(str(out_path))

    asyncio.run(_run())
    elapsed = time.time() - t0
    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"[Edge TTS] Done in {elapsed:.1f}s -> {out_path} ({size_mb:.2f} MB)")


def generate_piper(text: str, model_name: str = "en_US-ryan-high", out_path: pathlib.Path | None = None):
    import wave
    from piper import PiperVoice

    model_path = MODELS_DIR / f"{model_name}.onnx"
    out_path = out_path or (OUTPUT_DIR / f"ch1-10_Part-1_Piper_{model_name}.wav")
    t0 = time.time()

    voice = PiperVoice.load(str(model_path))
    with wave.open(str(out_path), "wb") as wav_file:
        voice.synthesize_wav(text, wav_file)

    elapsed = time.time() - t0
    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"[Piper] Done in {elapsed:.1f}s -> {out_path} ({size_mb:.2f} MB)")


def generate_kokoro(text: str, voice_name: str = "am_michael", out_path: pathlib.Path | None = None):
    from kokoro_onnx import Kokoro

    model_path = MODELS_DIR / "kokoro-v1.0.onnx"
    voices_path = MODELS_DIR / "voices-v1.0.bin"
    out_path = out_path or (OUTPUT_DIR / f"ch1-10_Part-1_Kokoro_{voice_name}.wav")
    t0 = time.time()

    kokoro = Kokoro(str(model_path), str(voices_path))

    # Group lines into comfortable chunks (~350-450 chars) for natural pacing and fast ONNX inference
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    chunks = []
    cur = []
    cur_len = 0
    for ln in lines:
        add = len(ln) + (1 if cur else 0)
        if cur and cur_len + add > 400:
            chunks.append(" ".join(cur))
            cur = [ln]
            cur_len = len(ln)
        else:
            cur.append(ln)
            cur_len += add
    if cur:
        chunks.append(" ".join(cur))

    print(f"[Kokoro] Synthesizing {len(chunks)} chunks with voice '{voice_name}'...")
    audio_parts = []
    sample_rate = 24000
    pause = np.zeros(int(sample_rate * 0.25), dtype=np.float32)

    for idx, chunk in enumerate(chunks, 1):
        samples, sr = kokoro.create(chunk, voice=voice_name, speed=1.0, lang="en-us")
        sample_rate = sr
        audio_parts.append(samples)
        audio_parts.append(pause)
        if idx % 10 == 0 or idx == len(chunks):
            print(f"[Kokoro] Progress: {idx}/{len(chunks)} chunks ({time.time() - t0:.1f}s)")

    full_audio = np.concatenate(audio_parts)
    sf.write(str(out_path), full_audio, sample_rate)

    elapsed = time.time() - t0
    dur_min = len(full_audio) / sample_rate / 60.0
    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"[Kokoro] Done in {elapsed:.1f}s -> {out_path} ({size_mb:.2f} MB, {dur_min:.1f} min)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("engine", choices=["edge", "piper", "kokoro"])
    parser.add_argument("--input", default=str(INPUT_FILE))
    parser.add_argument("--voice", default=None)
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    text = pathlib.Path(args.input).read_text(encoding="utf-8")

    if args.engine == "edge":
        generate_edge(text, voice=args.voice or "en-US-AndrewNeural")
    elif args.engine == "piper":
        generate_piper(text, model_name=args.voice or "en_US-ryan-high")
    elif args.engine == "kokoro":
        generate_kokoro(text, voice_name=args.voice or "am_michael")


if __name__ == "__main__":
    main()
