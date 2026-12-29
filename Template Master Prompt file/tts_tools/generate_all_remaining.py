import time
import asyncio
import pathlib
from generate_batch_edge import run_batch, DEFAULT_VOICE

STORY_DIR = pathlib.Path(r"c:\Users\pc\Documents\Projects\Marvel SCP 2\Story")
AUDIO_DIR = pathlib.Path(r"c:\Users\pc\Documents\Projects\Marvel SCP 2\Auido")

BATCHES = [
    "ch56-70",
    "ch71-85",
    "ch86-100",
    "ch101-115",
    "ch116-130",
    "ch131-145",
    "ch146-160",
]


async def main():
    t_start = time.time()
    completed = []
    skipped = []
    failed = []

    for idx, batch in enumerate(BATCHES, 1):
        in_dir = STORY_DIR / batch
        out_dir = AUDIO_DIR / batch
        merged_mp3 = out_dir / f"{batch}.mp3"
        merged_srt = out_dir / f"{batch}.srt"

        if merged_mp3.exists() and merged_srt.exists() and merged_mp3.stat().st_size > 100_000:
            print(f"\n[{idx}/{len(BATCHES)}] SKIP {batch} (already exists)", flush=True)
            skipped.append(batch)
            continue

        print(f"\n============================================================", flush=True)
        print(f"[{idx}/{len(BATCHES)}] STARTING {batch}", flush=True)
        print(f"============================================================", flush=True)
        try:
            await run_batch(
                in_dir,
                out_dir,
                voice=DEFAULT_VOICE,
                concurrency=4,
                cleanup_parts=True,
            )
            completed.append(batch)
        except Exception as e:
            print(f"[ERROR] Failed batch {batch}: {e}", flush=True)
            failed.append((batch, str(e)))

    total_min = (time.time() - t_start) / 60.0
    print("\n================ ALL BATCHES SUMMARY ================", flush=True)
    print(f"Completed: {len(completed)} -> {completed}", flush=True)
    print(f"Skipped:   {len(skipped)} -> {skipped}", flush=True)
    print(f"Failed:    {len(failed)} -> {failed}", flush=True)
    print(f"Total elapsed: {total_min:.1f} min", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
