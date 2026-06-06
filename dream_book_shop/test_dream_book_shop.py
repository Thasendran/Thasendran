"""
============================================================================
 Automated Test Suite - Dream Book Shop Dataset Processing Application
 Unit 20: Applied Programming and Design Principles
 Author: K.S. Thasendran / E238750
============================================================================

Seven main automated test cases (TC01 - TC07) validate dataset preparation
and the six required analysis features.

Tool automation parameters used:
    * Test case ID        - TC01 .. TC07
    * Controlled test data - seven known sample records (build_sample_books)
    * Expected result      - calculated before execution
    * Assertion statement  - compares actual vs expected automatically
    * Pass/Fail status     - reported per test
    * Execution environment- Python / Google Colab
    * Repeatable execution - tests can be re-run after code changes

The suite follows the Arrange-Act-Assert structure used by the unittest
and pytest frameworks. It is written here with the standard `unittest`
module so it runs anywhere (Colab, terminal, CI).
============================================================================
"""

import os
import unittest

from dream_book_shop_app import (
    Book, DataCleaner,
    PublicationTrendAnalysis, TopAuthorAnalysis,
    LanguageDistributionAnalysis, PublisherAnalysis,
    MissingISBNAnalysis, YearLanguageAnalysis,
    ChartGenerator,
)


def build_sample_books():
    """Seven controlled raw records used by every test case.

    Designed so the cleaned data produces the exact expected results in the
    assignment test plan (TC01-TC07).

    Layout:
        R1 2020 English  Author One  Publisher A  ISBN present
        R2 2020 English  Author One  Publisher B  ISBN present
        R3 2021 French   Author One  Publisher C  ISBN present  (Author One = 3)
        R4 2021 English  Author Two  Publisher A  ISBN BLANK
        R5 2022 German   Author Two  Publisher B  ISBN None     (Author Two = 2)
        R6 2022 English  <blank>     Publisher C  ISBN present  (-> Unknown Author)
        R7 bad-year <blank lang> Author Three <blank pub> ISBN present
    """
    return [
        Book("GB1", "Book 1", "Author One",   "Publisher A", "9781111111111", "English", "2020"),
        Book("GB2", "Book 2", "Author One",   "Publisher B", "9782222222222", "English", "2020"),
        Book("GB3", "Book 3", "Author One",   "Publisher C", "9783333333333", "French",  "2021"),
        Book("GB4", "Book 4", "Author Two",   "Publisher A", "",              "English", "2021"),
        Book("GB5", "Book 5", "Author Two",   "Publisher B", None,            "German",  "2022"),
        Book("GB6", "Book 6", "",             "Publisher C", "9786666666666", "English", "2022"),
        Book("GB7", "Book 7", "Author Three", "",            "9787777777777", "",        "n.d."),
    ]


class DreamBookShopTests(unittest.TestCase):

    def setUp(self):
        # Arrange: clean the controlled sample once per test
        self.books = DataCleaner().clean_books(build_sample_books())

    # -- TC01 ---------------------------------------------------------------
    def test_TC01_dataset_loading_and_cleaning(self):
        """Records are loaded and cleaned: defaults applied, bad year -> None."""
        self.assertEqual(len(self.books), 7)
        self.assertEqual(self.books[5].author, "Unknown Author")     # blank author
        self.assertEqual(self.books[6].publisher, "Unknown Publisher")  # blank publisher
        self.assertEqual(self.books[6].language, "Unknown Language")    # blank language
        self.assertIsNone(self.books[6].year)                        # invalid year "n.d."

    # -- TC02 ---------------------------------------------------------------
    def test_TC02_publication_trends(self):
        """Books counted correctly per year (invalid year excluded)."""
        result = PublicationTrendAnalysis().analyse(self.books)
        self.assertEqual(result, {2020: 2, 2021: 2, 2022: 2})

    # -- TC03 ---------------------------------------------------------------
    def test_TC03_top_authors(self):
        """Author One ranked first with three books."""
        result = TopAuthorAnalysis().analyse(self.books)
        top_author, top_count = next(iter(result.items()))
        self.assertEqual(top_author, "Author One")
        self.assertEqual(top_count, 3)

    # -- TC04 ---------------------------------------------------------------
    def test_TC04_language_distribution(self):
        """Books counted correctly by language (incl. cleaned Unknown Language)."""
        result = LanguageDistributionAnalysis().analyse(self.books)
        self.assertEqual(result["English"], 4)
        self.assertEqual(result["French"], 1)
        self.assertEqual(result["German"], 1)
        self.assertEqual(result["Unknown Language"], 1)

    # -- TC05 ---------------------------------------------------------------
    def test_TC05_publisher_analysis(self):
        """Books counted correctly by publisher (incl. cleaned Unknown Publisher)."""
        result = PublisherAnalysis().analyse(self.books)
        self.assertEqual(result["Publisher A"], 2)
        self.assertEqual(result["Publisher B"], 2)
        self.assertEqual(result["Publisher C"], 2)
        self.assertEqual(result["Unknown Publisher"], 1)

    # -- TC06 ---------------------------------------------------------------
    def test_TC06_missing_isbn(self):
        """Missing ISBN count and percentage are correct (2 of 7 = 28.57%)."""
        result = MissingISBNAnalysis().analyse(self.books)
        self.assertEqual(result["total_books"], 7)
        self.assertEqual(result["missing_isbn"], 2)
        self.assertEqual(result["missing_percentage"], 28.57)

    # -- TC07 ---------------------------------------------------------------
    def test_TC07_year_language(self):
        """Books grouped correctly by year and language."""
        result = YearLanguageAnalysis().analyse(self.books)
        expected = {
            2020: {"English": 2},
            2021: {"French": 1, "English": 1},
            2022: {"German": 1, "English": 1},
        }
        self.assertEqual(result, expected)

    # -- Extra: output (chart generation) test ------------------------------
    def test_chart_generation_creates_file(self):
        """ChartGenerator saves a chart image file to the output folder."""
        data = PublicationTrendAnalysis().analyse(self.books)
        generator = ChartGenerator(output_dir="outputs")
        path = generator.generate("line", data, "Test Trend", "test_trend.png")
        self.assertTrue(os.path.exists(path))
        os.remove(path)  # clean up after the test


if __name__ == "__main__":
    # verbosity=2 prints each test name and PASS/FAIL - good screenshot evidence
    unittest.main(verbosity=2)
