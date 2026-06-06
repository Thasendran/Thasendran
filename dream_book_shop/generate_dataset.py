"""
generate_dataset.py
-------------------
Utility script that builds a realistic sample of book metadata for the
Dream Book Shop dataset processing application.

The generated file (books_sample.csv) mimics the WorkWithData / British
National Bibliography structure used in the assignment. It deliberately
includes a small proportion of missing ISBN values, blank authors,
blank publishers and invalid publication years so that the data-cleaning
and missing-ISBN analysis features have realistic data to process.

Run once:
    python generate_dataset.py
"""

import csv
import random

random.seed(42)  # fixed seed -> reproducible dataset (supports repeatable testing)

OUTPUT_FILE = "datasets/books_sample.csv"
TARGET_ROWS = 500

# --- Reference data used to build believable records --------------------------
AUTHORS = [
    "Alan Moore", "Neil Gaiman", "Frank Miller", "Stan Lee", "Grant Morrison",
    "Brian K. Vaughan", "Jack Kirby", "Will Eisner", "Robert Kirkman",
    "Marjane Satrapi", "Art Spiegelman", "Garth Ennis", "Mark Millar",
    "Brian Michael Bendis", "Chris Claremont", "Osamu Tezuka", "Herge",
    "Raina Telgemeier", "Jeff Smith", "Bryan Lee O'Malley",
]

PUBLISHERS = [
    "DC Comics", "Marvel Comics", "Image Comics", "Dark Horse Comics",
    "Vertigo", "IDW Publishing", "Pantheon Books", "Drawn and Quarterly",
    "Fantagraphics", "Scholastic",
]

LANGUAGES = ["English", "French", "German", "Japanese", "Spanish", "Italian"]
# Weighted so English dominates (realistic for a UK retailer's catalogue)
LANGUAGE_WEIGHTS = [60, 10, 8, 12, 6, 4]

TITLE_PREFIX = [
    "The", "Tales of", "Chronicles of", "Adventures in", "Legends of",
    "Secret", "Amazing", "Dark", "Eternal", "Shadow of the",
]
TITLE_CORE = [
    "Watchmen", "Sandman", "Sin City", "Spider-Man", "Batman", "Saga",
    "Maus", "Persepolis", "Bone", "Hellboy", "Daredevil", "X-Men",
    "Astro City", "Preacher", "Akira", "Tintin", "Smile", "Fables",
]


def make_title():
    return f"{random.choice(TITLE_PREFIX)} {random.choice(TITLE_CORE)}"


def make_isbn():
    """Return a 13-digit ISBN-like string."""
    return "978" + "".join(str(random.randint(0, 9)) for _ in range(10))


def build_rows():
    rows = []
    for i in range(1, TARGET_ROWS + 1):
        bnb_id = f"GB{i:06d}"
        title = make_title()
        author = random.choice(AUTHORS)
        publisher = random.choice(PUBLISHERS)
        language = random.choices(LANGUAGES, weights=LANGUAGE_WEIGHTS, k=1)[0]
        year = str(random.randint(1986, 2024))
        isbn = make_isbn()

        # Inject realistic data-quality issues ~ a small percentage of rows
        roll = random.random()
        if roll < 0.08:          # ~8% missing ISBN
            isbn = ""
        elif roll < 0.11:        # ~3% blank author
            author = ""
        elif roll < 0.13:        # ~2% blank publisher
            publisher = ""
        elif roll < 0.15:        # ~2% invalid / missing year
            year = random.choice(["", "n.d.", "unknown"])

        rows.append({
            "BNB_ID": bnb_id,
            "Title": title,
            "Author": author,
            "Publisher": publisher,
            "ISBN": isbn,
            "Language": language,
            "Year": year,
        })
    return rows


def main():
    import os
    os.makedirs("datasets", exist_ok=True)
    rows = build_rows()
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["BNB_ID", "Title", "Author", "Publisher",
                        "ISBN", "Language", "Year"],
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} records to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
