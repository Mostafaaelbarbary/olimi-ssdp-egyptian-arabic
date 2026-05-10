import json
from pathlib import Path

import pandas as pd
import yaml


def load_config(config_path: str = "config.yaml") -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def write_jsonl(records: list[dict], output_path: str) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def main():
    config = load_config()

    review_path = Path(config["paths"]["reviewed"])
    final_manifest_path = config["paths"]["final_manifest"]

    if not review_path.exists():
        raise FileNotFoundError(
            f"Review file not found: {review_path}. Run review_app.py and save review results first."
        )

    df = pd.read_csv(review_path)

    approved = df[df["review_decision"] == "approved"].copy()

    final_records = []

    for _, row in approved.iterrows():
        final_records.append(
            {
                "audio_filepath": row["audio_path"],
                "text": row["text"],
                "duration_sec": float(row["duration_sec"]),
                "sample_rate": int(row["sample_rate"]),
                "dialect": row["dialect"],
                "category": row["category"],
                "source": "synthetic_tts_reviewed",
                "tts_voice": row["tts_voice"],
            }
        )

    write_jsonl(final_records, final_manifest_path)

    print(f"Exported {len(final_records)} approved samples to {final_manifest_path}")


if __name__ == "__main__":
    main()