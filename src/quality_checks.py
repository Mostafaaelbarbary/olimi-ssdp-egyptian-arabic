import json
from pathlib import Path

import librosa
import numpy as np
import pandas as pd
import yaml


def load_config(config_path: str = "config.yaml") -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def read_jsonl(path: str) -> list[dict]:
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))
    return records


def estimate_silence_ratio(audio: np.ndarray, threshold: float = 0.01) -> float:
    if len(audio) == 0:
        return 1.0

    silent_samples = np.abs(audio) < threshold
    return float(np.mean(silent_samples))


def analyze_audio(audio_path: str, config: dict) -> dict:
    quality_cfg = config["quality"]

    y, sr = librosa.load(audio_path, sr=None)

    duration_sec = librosa.get_duration(y=y, sr=sr)
    rms = float(np.sqrt(np.mean(y**2))) if len(y) > 0 else 0.0
    silence_ratio = estimate_silence_ratio(y)

    issues = []

    if duration_sec < quality_cfg["min_duration_sec"]:
        issues.append("too_short")

    if duration_sec > quality_cfg["max_duration_sec"]:
        issues.append("too_long")

    if rms < quality_cfg["min_rms"]:
        issues.append("low_volume")

    if silence_ratio > quality_cfg["max_silence_ratio"]:
        issues.append("high_silence")

    return {
        "duration_sec": round(duration_sec, 3),
        "sample_rate": sr,
        "rms": round(rms, 6),
        "silence_ratio": round(silence_ratio, 3),
        "auto_quality_status": "pass" if not issues else "review_needed",
        "auto_quality_issues": ",".join(issues),
    }


def main():
    config = load_config()

    synthesis_manifest_path = "manifests/synthesis_manifest.jsonl"
    output_path = Path("manifests/quality_manifest.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    records = read_jsonl(synthesis_manifest_path)

    analyzed_records = []

    for record in records:
        if record.get("status") not in ["synthesized", "skipped_existing"]:
            analyzed_records.append(
                {
                    **record,
                    "auto_quality_status": "failed_synthesis",
                    "auto_quality_issues": "missing_audio",
                }
            )
            continue

        audio_path = record["audio_path"]

        try:
            quality = analyze_audio(audio_path, config)
            analyzed_records.append({**record, **quality})
        except Exception as e:
            analyzed_records.append(
                {
                    **record,
                    "auto_quality_status": "analysis_failed",
                    "auto_quality_issues": str(e),
                }
            )

    df = pd.DataFrame(analyzed_records)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print(f"Quality manifest saved to {output_path}")


if __name__ == "__main__":
    main()  