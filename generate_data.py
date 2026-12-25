"""Create made-up cohort data. No real people are represented."""
import csv
import random
from pathlib import Path

SKILLS = [
    "Innovation Skills", "Hardware Engineering", "Software Engineering",
    "Product Development", "Industrial Automation", "Professional Practices",
]


def main():
    random.seed(42)
    out = Path(__file__).parent / "data"
    out.mkdir(exist_ok=True)
    for cohort, size in ((1, 30), (2, 36)):
        with open(out / f"cohort_{cohort}.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["name"] + [f"before_{s}" for s in SKILLS] + [f"after_{s}" for s in SKILLS])
            for i in range(1, size + 1):
                before = [random.randint(1, 3) for _ in SKILLS]
                after = [min(5, b + random.choice([0, 1, 1, 2])) for b in before]
                writer.writerow([f"Student {cohort}-{i:02d}"] + before + after)


if __name__ == "__main__":
    main()
