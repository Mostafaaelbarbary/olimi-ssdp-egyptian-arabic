from pathlib import Path

import pandas as pd
import streamlit as st
import yaml


def load_config(config_path: str = "config.yaml") -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    config = load_config()

    quality_manifest_path = Path("manifests/quality_manifest.csv")
    review_output_path = Path(config["paths"]["reviewed"])
    review_output_path.parent.mkdir(parents=True, exist_ok=True)

    st.set_page_config(page_title="Egyptian Arabic SSDP Review", layout="wide")
    st.title("Egyptian Arabic Synthetic Speech Review")

    if not quality_manifest_path.exists():
        st.error("Quality manifest not found. Run src/quality_checks.py first.")
        return

    df = pd.read_csv(quality_manifest_path)

    st.write("Review text/audio pairs before exporting the final STT dataset.")

    status_filter = st.selectbox(
        "Filter by automatic quality status",
        ["all"] + sorted(df["auto_quality_status"].dropna().unique().tolist()),
    )

    if status_filter != "all":
        df = df[df["auto_quality_status"] == status_filter]

    review_rows = []

    for _, row in df.iterrows():
        st.divider()

        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader(row["id"])
            st.write("**Text:**", row["text"])
            st.write("**Category:**", row["category"])
            st.write("**Auto status:**", row["auto_quality_status"])
            st.write("**Issues:**", row.get("auto_quality_issues", ""))

        with col2:
            audio_path = row["audio_path"]
            if isinstance(audio_path, str) and Path(audio_path).exists():
                st.audio(audio_path)
            else:
                st.warning("Audio file missing")

        decision = st.radio(
            f"Decision for {row['id']}",
            ["approved", "rejected", "needs_fix"],
            horizontal=True,
            key=f"decision_{row['id']}",
        )

        notes = st.text_input(
            f"Reviewer notes for {row['id']}",
            key=f"notes_{row['id']}",
        )

        review_rows.append(
            {
                **row.to_dict(),
                "review_decision": decision,
                "review_notes": notes,
            }
        )

    if st.button("Save review results"):
        reviewed_df = pd.DataFrame(review_rows)
        reviewed_df.to_csv(review_output_path, index=False, encoding="utf-8-sig")
        st.success(f"Review saved to {review_output_path}")


if __name__ == "__main__":
    main()