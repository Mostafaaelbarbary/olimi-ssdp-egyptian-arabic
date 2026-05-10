import json
import random
from pathlib import Path
import yaml


def load_config(config_path: str = "config.yaml") -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


PROMPT_CATEGORIES = {
    "daily_conversation": [
        "عامل إيه يا صاحبي؟",
        "إنت رايح فين دلوقتي؟",
        "أنا وصلت البيت خلاص.",
        "استنى عليا خمس دقايق.",
        "الجو حر أوي النهارده.",
    ],
    "numbers_and_dates": [
        "معادي الساعة خمسة ونص.",
        "رقمي الجديد صفر عشرة اتنين تلاتة أربعة خمسة ستة سبعة.",
        "الاجتماع يوم الخميس الجاي.",
        "أنا اتولدت سنة ألف تسعمية خمسة وتسعين.",
        "الفاتورة طلعت بمية وخمسين جنيه.",
    ],
    "code_switching": [
        "ابعتلي اللينك على الواتساب.",
        "أنا عندي ميتينج أونلاين بعد شوية.",
        "النت عندي بطيء جدًا.",
        "افتح الأبلكيشن وسجل دخول.",
        "عملت أبديت للسيستم إمبارح.",
    ],
    "egyptian_slang": [
        "إيه الأخبار يا معلم؟",
        "الدنيا زحمة جدًا في الشارع.",
        "الموضوع ده مش ظابط معايا.",
        "خلينا نشوف حل تاني.",
        "أنا مش مركز خالص النهارده.",
    ],
    "edge_cases": [
        "آه، لأ، ممكن بعدين.",
        "هو قالك تيجي الساعة كام؟",
        "مش عارف أقولك إيه بصراحة.",
        "طب ما تجرب تقفل وتفتح تاني.",
        "يعني هو الموضوع بسيط بس محتاج تركيز.",
    ],
}


def generate_prompts(num_prompts: int) -> list[dict]:
    prompts = []
    used_texts = set()

    all_categories = list(PROMPT_CATEGORIES.keys())

    while len(prompts) < num_prompts:
        category = random.choice(all_categories)
        text = random.choice(PROMPT_CATEGORIES[category])

        # Skip duplicates
        if text in used_texts:
            continue

        used_texts.add(text)

        prompts.append(
            {
                "id": f"utt_{len(prompts)+1:04d}",
                "text": text,
                "dialect": "egyptian_arabic",
                "category": category,
                "source": "template_seeded",
            }
        )

    return prompts


def save_jsonl(records: list[dict], output_path: str) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def main():
    config = load_config()
    num_prompts = config["generation"]["num_prompts"]
    output_path = config["paths"]["prompts"]

    prompts = generate_prompts(num_prompts)
    save_jsonl(prompts, output_path)

    print(f"Generated {len(prompts)} prompts at {output_path}")


if __name__ == "__main__":
    main()  