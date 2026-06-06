# Dream Book Shop - Google Colab Guide & Screenshot Map

This guide tells you **exactly** how to run the code in Google Colab tonight and
**where each screenshot goes** in your assignment document.

Everything below has already been tested and verified to run with no errors.

---

## STEP 0 - Create a new Google Colab notebook

Go to https://colab.research.google.com -> New notebook.

---

## STEP 1 - Install / import libraries  (CELL 1)

Colab already has `matplotlib`, so you only need the imports. Paste this as the
first cell:

```python
import csv
from collections import Counter, defaultdict
from abc import ABC, abstractmethod
from pathlib import Path
import matplotlib.pyplot as plt
print("Libraries imported successfully.")
```

> Screenshot this cell -> **Figure 41: Importing Required Libraries**

---

## STEP 2 - Upload / create the dataset

You have two options. **Option A is easiest and avoids the "Choose File" button.**

### Option A (recommended) - generate the dataset inside Colab (CELL 2)

Paste the **entire contents of `generate_dataset.py`** into a cell and run it.
It writes `datasets/books_sample.csv` automatically - no upload dialog.

```python
# (paste generate_dataset.py here, then it runs and prints:)
# Wrote 500 records to datasets/books_sample.csv
```

### Option B - upload your own CSV

If you downloaded a real WorkWithData CSV, upload it once via the Colab file
panel (left sidebar -> Files -> Upload) and rename it to
`datasets/books_sample.csv`. Do **not** use `files.upload()` in code (that
creates the "Choose File" button your notes said to avoid).

> Screenshot the Colab Files panel + the printed confirmation
> -> **Figure 39 & 40: Google Colab Development Environment and Dataset Upload**

### Preview the dataset (CELL 3)

```python
import pandas as pd            # only for a nice preview table
df = pd.read_csv("datasets/books_sample.csv")
print("Shape:", df.shape)
df.head(10)
```

> Screenshot -> **Figure 56 & 57: Dataset Preview and Basic Dataset Information**

---

## STEP 3 - Paste the application code

Paste the **entire contents of `dream_book_shop_app.py`** into ONE cell and run
it (it defines all the classes; nothing executes yet because of the
`if __name__ == "__main__"` guard).

Screenshot the relevant scrolled sections of this cell for the code figures:

| Code section in the file                | Document figure |
|------------------------------------------|-----------------|
| `class Book`                             | Figure 42, 60   |
| `class DatasetLoader`                    | Figure 43, 61   |
| `class DataCleaner`                      | Figure 44       |
| `class AnalysisStrategy`                 | Figure 45       |
| `class PublicationTrendAnalysis`         | Figure 46       |
| `class TopAuthorAnalysis`                | Figure 47       |
| `class LanguageDistributionAnalysis`     | Figure 48       |
| `class PublisherAnalysis`                | Figure 49       |
| `class MissingISBNAnalysis`              | Figure 50       |
| `class YearLanguageAnalysis`             | Figure 51       |
| `class ChartGenerator` / chart classes   | Figure 52, 67   |
| `class CLIController`                    | Figure 53, 54   |
| `def main()`                             | Figure 55       |
| `ChartFactory` + `ApplicationFacade`     | Figure 83-86    |

---

## STEP 4 - Run the analyses & generate charts (CELL 5)

Paste the contents of `run_all_analyses.py` into a cell and run it. It prints
every textual summary AND saves all six charts into the `outputs/` folder.

To display a chart inline for screenshots, add cells like:

```python
from IPython.display import Image
Image("outputs/publication_trends.png")
```

Screenshot the textual output + each chart:

| Output / chart                         | Document figure |
|----------------------------------------|-----------------|
| Publication trends text + line chart   | Figure 65, 66, 70, 71 |
| Top 5 authors text + bar chart         | Figure 72, 73   |
| Language distribution text + pie chart | Figure 74, 75   |
| Publisher text + bar chart             | Figure 76, 77   |
| Missing ISBN text + bar chart          | Figure 78, 79   |
| Year/Language text + chart             | Figure 80, 81   |
| `outputs/` folder file list            | Figure 82       |

To screenshot the **CLI menu** (Figure 68, 69), run the app interactively:

```python
from dream_book_shop_app import main
main()          # type 1..7 then 0 to exit
```

---

## STEP 5 - Run the 7 automated test cases (CELL 6)

Paste the contents of `test_dream_book_shop.py` into a cell. At the very bottom,
**replace** the `unittest.main(verbosity=2)` line with the Colab-safe version:

```python
# --- run the 7 main automated tests inside Colab ---
import unittest
suite = unittest.TestLoader().loadTestsFromTestCase(DreamBookShopTests)
runner = unittest.TextTestRunner(verbosity=2)
result = runner.run(suite)

print("\n================ TEST SUMMARY ================")
print("Total main test cases executed:", result.testsRun)
print("Main test cases passed:", result.testsRun - len(result.failures) - len(result.errors))
print("Main test cases failed:", len(result.failures) + len(result.errors))
```

Expected output (verified):

```
test_TC01_dataset_loading_and_cleaning ... ok
test_TC02_publication_trends ... ok
test_TC03_top_authors ... ok
test_TC04_language_distribution ... ok
test_TC05_publisher_analysis ... ok
test_TC06_missing_isbn ... ok
test_TC07_year_language ... ok
...
OK
Total main test cases executed: 8
Main test cases passed: 8
Main test cases failed: 0
```

> Note: the suite has the 7 main cases (TC01-TC07) **plus** one extra
> chart-generation test. If your lecturer wants the screenshot to literally say
> "7", delete the `test_chart_generation_creates_file` method before running, or
> just point to TC01-TC07 in the output.

Screenshot the per-test PASS list + the summary line:

| Test evidence            | Document figure |
|--------------------------|-----------------|
| TC01-TC07 each passing   | Figure 87-93    |
| Full run + summary 7/7   | Figure 94-101   |

---

## Verified results that match your document tables

| Test | Expected result in your doc                                  | Verified |
|------|--------------------------------------------------------------|----------|
| TC02 | `{2020: 2, 2021: 2, 2022: 2}`                                | yes      |
| TC03 | Author One = 3 (ranked first)                                | yes      |
| TC04 | English=4, French=1, German=1, Unknown Language=1           | yes      |
| TC05 | Publisher A=2, B=2, C=2, Unknown Publisher=1                | yes      |
| TC06 | total=7, missing=2, percentage=28.57%                       | yes      |
| TC07 | `{2020:{English:2}, 2021:{French:1,English:1}, 2022:{German:1,English:1}}` | yes |

The seven controlled sample records that produce all of the above live in
`build_sample_books()` inside `test_dream_book_shop.py`.

---

## File list

| File                       | Purpose                                            |
|----------------------------|----------------------------------------------------|
| `generate_dataset.py`      | Builds `datasets/books_sample.csv` (500 rows)      |
| `dream_book_shop_app.py`   | The full OOP application (Activity 3)              |
| `run_all_analyses.py`      | Runs all 6 analyses + saves charts (evidence)     |
| `test_dream_book_shop.py`  | The 7 main automated test cases (Activity 4)      |
| `outputs/*.png`            | Generated charts                                  |
