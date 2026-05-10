import asyncio
import json
from pathlib import Path

import edge_tts
import yaml
from tqdm import tqdm


def load_config(config_path: str = "config.yaml") -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def read_jsonl(path: str) -> list[dict]:
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))
    return records


def append_jsonl(record: dict, path: str) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


async def synthesize_one(record: dict, config: dict) -> dict:
    audio_dir = Path(config["paths"]["audio_dir"])
    audio_dir.mkdir(parents=True, exist_ok=True)

    voice = config["tts"]["voice"]
    audio_path = audio_dir / f"{record['id']}.mp3"

    # Caching / resumability:
    # If the file already exists, skip synthesis.
    if audio_path.exists():
        return {
            **record,
            "audio_path": str(audio_path),
            "tts_voice": voice,
            "status": "skipped_existing",
        }

    communicate = edge_tts.Communicate(record["text"], voice)
    await communicate.save(str(audio_path))

    return {
        **record,
        "audio_path": str(audio_path),
        "tts_voice": voice,
        "status": "synthesized",
    }


async def synthesize_all():
    config = load_config()

    prompts_path = config["paths"]["prompts"]
    records = read_jsonl(prompts_path)

    synthesis_manifest = "manifests/synthesis_manifest.jsonl"

    retry_count = config["tts"]["retry_count"]

    for record in tqdm(records, desc="Synthesizing audio"):
        success = False
        last_error = None

        for attempt in range(1, retry_count + 1):
            try:
                result = await synthesize_one(record, config)
                append_jsonl(result, synthesis_manifest)
                success = True
                break
            except Exception as e:
                last_error = str(e)

        if not success:
            error_record = {
                **record,
                "audio_path": None,
                "tts_voice": config["tts"]["voice"],
                "status": "failed",
                "error": last_error,
            }
            append_jsonl(error_record, synthesis_manifest)


if __name__ == "__main__":
    asyncio.run(synthesize_all())