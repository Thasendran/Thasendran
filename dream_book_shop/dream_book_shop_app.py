"""
============================================================================
 Dream Book Shop - Dataset Processing Application
 Unit 20: Applied Programming and Design Principles
 Author: K.S. Thasendran / E238750
============================================================================

A Command-Line Interface (CLI) data analysis application that processes
book metadata and produces textual summaries and visual charts.

The application is built using Object-Oriented Programming with SOLID
principles, clean coding techniques and three design patterns:
    * Strategy Pattern      -> interchangeable analysis algorithms
    * Factory Method Pattern -> ChartFactory creates the correct chart
    * Facade Pattern        -> ApplicationFacade coordinates the subsystem

Supported analyses:
    1. Publication Trends Over Time
    2. Top 5 Most Prolific Authors
    3. Language Distribution
    4. Books Published by Each Publisher
    5. Missing ISBN Analysis
    6. Books Published Per Year Categorised by Language
============================================================================
"""

# ---------------------------------------------------------------------------
# 3.1.1  Importing Required Libraries
# ---------------------------------------------------------------------------
import csv                          # read book records from the CSV dataset
from collections import Counter     # efficient counting of repeated values
from collections import defaultdict # grouped analysis (year -> language)
from abc import ABC, abstractmethod # abstraction for the analysis strategy
from pathlib import Path            # safe, portable file-path handling
import matplotlib
matplotlib.use("Agg")               # non-interactive backend (safe for Colab/servers)
import matplotlib.pyplot as plt     # bar, line and pie chart generation


# ===========================================================================
# 3.1.2  Book Model Class
# ===========================================================================
class Book:
    """Represents a single bibliographic record from the dataset.

    Groups all book-related data inside one object (encapsulation) so the
    rest of the application works with structured objects instead of raw
    CSV rows. Single Responsibility: it only holds book data.
    """

    def __init__(self, bnb_id, title, author, publisher, isbn, language, year):
        self.bnb_id = bnb_id
        self.title = title
        self.author = author
        self.publisher = publisher
        self.isbn = isbn
        self.language = language
        self.year = year  # cleaned to int or None by the DataCleaner

    def __repr__(self):
        return f"Book({self.title!r}, {self.author!r}, {self.year})"


# ===========================================================================
# 3.1.3  Dataset Loader Class
# ===========================================================================
class DatasetLoader:
    """Reads the CSV dataset and converts each row into a Book object.

    Single Responsibility: only handles file loading. It performs no
    analysis, cleaning or chart generation.
    """

    def __init__(self, file_path):
        self.file_path = Path(file_path)

    def load_books(self):
        # Fail clearly if the dataset file is missing instead of crashing later
        if not self.file_path.exists():
            raise FileNotFoundError(f"Dataset file not found: {self.file_path}")

        books = []
        with open(self.file_path, "r", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)  # access values by column name
            for row in reader:
                book = Book(
                    bnb_id=(row.get("BNB_ID") or "").strip(),
                    title=(row.get("Title") or "").strip(),
                    author=(row.get("Author") or "").strip(),
                    publisher=(row.get("Publisher") or "").strip(),
                    isbn=(row.get("ISBN") or "").strip(),
                    language=(row.get("Language") or "").strip(),
                    year=(row.get("Year") or "").strip(),
                )
                books.append(book)
        return books


# ===========================================================================
# 3.1.4  Data Cleaner Class
# ===========================================================================
class DataCleaner:
    """Validates and normalises book records before analysis.

    Replaces blank text fields with consistent labels and validates the
    publication year. Missing ISBN values are intentionally preserved so
    the Missing ISBN analysis can detect them.
    """

    MIN_YEAR = 1450   # roughly the start of printed books
    MAX_YEAR = 2025

    def clean_books(self, books):
        for book in books:
            if not book.author:
                book.author = "Unknown Author"
            if not book.publisher:
                book.publisher = "Unknown Publisher"
            if not book.language:
                book.language = "Unknown Language"
            # ISBN is NOT defaulted - blank means "missing" for analysis
            book.year = self.clean_year(book.year)
        return books

    def clean_year(self, raw_year):
        """Return a valid integer year, or None when the value is invalid."""
        try:
            year = int(str(raw_year).strip())
        except (ValueError, TypeError):
            return None
        if self.MIN_YEAR <= year <= self.MAX_YEAR:
            return year
        return None


# ===========================================================================
# Book Repository (stores the cleaned collection - aggregation)
# ===========================================================================
class BookRepository:
    """Stores and provides access to the cleaned collection of Book objects.

    Aggregation: it manages many Book objects while each book remains an
    independent record. Loading the dataset once and reusing it improves
    efficiency.
    """

    def __init__(self):
        self._books = []

    def add_books(self, books):
        self._books.extend(books)

    def get_all_books(self):
        return self._books

    def get_total_books(self):
        return len(self._books)


# ===========================================================================
# 3.1.5  Analysis Strategy Interface  (Strategy Pattern)
# ===========================================================================
class AnalysisStrategy(ABC):
    """Common interface for all analysis algorithms.

    Each concrete strategy implements analyse() differently (polymorphism)
    while sharing the same contract. New analyses can be added without
    changing existing ones (Open-Closed Principle).
    """

    name = "Analysis"

    @abstractmethod
    def analyse(self, books):
        """Return a structured result for the given list of Book objects."""
        raise NotImplementedError


# ===========================================================================
# 3.1.6  Publication Trend Analysis
# ===========================================================================
class PublicationTrendAnalysis(AnalysisStrategy):
    """Count of books published per year (invalid years ignored)."""

    name = "Publication Trends Over Time"

    def analyse(self, books):
        counter = Counter(b.year for b in books if b.year is not None)
        # return a dict sorted by year for chronological display
        return dict(sorted(counter.items()))


# ===========================================================================
# 3.1.7  Top Five Author Analysis
# ===========================================================================
class TopAuthorAnalysis(AnalysisStrategy):
    """Identify the five authors with the highest number of books."""

    name = "Top 5 Most Prolific Authors"

    def analyse(self, books):
        counter = Counter(b.author for b in books)
        return dict(counter.most_common(5))


# ===========================================================================
# 3.1.8  Language Distribution Analysis
# ===========================================================================
class LanguageDistributionAnalysis(AnalysisStrategy):
    """Count of books available in each language."""

    name = "Language Distribution"

    def analyse(self, books):
        counter = Counter(b.language for b in books)
        return dict(counter.most_common())


# ===========================================================================
# 3.1.9  Publisher Analysis
# ===========================================================================
class PublisherAnalysis(AnalysisStrategy):
    """Number of books published by each publisher (top 10 for readability)."""

    name = "Books Published by Each Publisher"

    def analyse(self, books):
        counter = Counter(b.publisher for b in books)
        return dict(counter.most_common(10))


# ===========================================================================
# 3.1.10  Missing ISBN Analysis
# ===========================================================================
class MissingISBNAnalysis(AnalysisStrategy):
    """Count and percentage of records without a usable ISBN."""

    name = "Missing ISBN Analysis"

    def analyse(self, books):
        total = len(books)
        missing = sum(1 for b in books if not b.isbn or not b.isbn.strip())
        # guard against division by zero on an empty dataset
        percentage = round((missing / total) * 100, 2) if total else 0.0
        return {
            "total_books": total,
            "missing_isbn": missing,
            "missing_percentage": percentage,
            "present_isbn": total - missing,
        }


# ===========================================================================
# 3.1.11  Books Published Per Year Categorised by Language
# ===========================================================================
class YearLanguageAnalysis(AnalysisStrategy):
    """Nested counts: publication year -> language -> number of books."""

    name = "Books Published Per Year Categorised by Language"

    def analyse(self, books):
        grouped = defaultdict(lambda: defaultdict(int))
        for book in books:
            if book.year is not None:
                grouped[book.year][book.language] += 1
        # convert nested defaultdicts into plain dicts, sorted by year
        return {year: dict(langs) for year, langs in sorted(grouped.items())}


# ===========================================================================
# 3.1.12  Chart Generator + Chart hierarchy  (Factory Method Pattern)
# ===========================================================================
class Chart(ABC):
    """Abstract base chart. Defines shared behaviour for all chart types
    (Liskov Substitution: any subclass can be used where a Chart is expected).
    """

    def __init__(self, output_dir="outputs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def generate(self, data, title, file_name):
        raise NotImplementedError

    def _save(self, file_name):
        path = self.output_dir / file_name
        plt.tight_layout()
        plt.savefig(path)
        plt.close()
        return str(path)


class BarChart(Chart):
    """Bar chart for ranked / category data (authors, publishers)."""

    def generate(self, data, title, file_name):
        plt.figure(figsize=(9, 5))
        plt.bar(list(map(str, data.keys())), list(data.values()),
                color="#4C72B0")
        plt.title(title)
        plt.ylabel("Number of Books")
        plt.xticks(rotation=45, ha="right")
        return self._save(file_name)


class LineChart(Chart):
    """Line chart for time-based data (publication trends)."""

    def generate(self, data, title, file_name):
        plt.figure(figsize=(9, 5))
        plt.plot(list(data.keys()), list(data.values()),
                 marker="o", color="#C44E52")
        plt.title(title)
        plt.xlabel("Publication Year")
        plt.ylabel("Number of Books")
        plt.grid(True, linestyle="--", alpha=0.5)
        return self._save(file_name)


class PieChart(Chart):
    """Pie chart for proportional data (language distribution)."""

    def generate(self, data, title, file_name):
        plt.figure(figsize=(7, 7))
        plt.pie(list(data.values()), labels=list(data.keys()),
                autopct="%1.1f%%", startangle=90)
        plt.title(title)
        return self._save(file_name)


class ChartFactory:
    """Factory Method: creates the correct Chart object on request.

    Keeps chart-object creation out of the controller / analysis code and
    allows new chart types to be added without changing existing logic.
    """

    @staticmethod
    def create_chart(chart_type, output_dir="outputs"):
        chart_type = chart_type.lower()
        if chart_type == "bar":
            return BarChart(output_dir)
        if chart_type == "line":
            return LineChart(output_dir)
        if chart_type == "pie":
            return PieChart(output_dir)
        raise ValueError(f"Unknown chart type: {chart_type}")


class ChartGenerator:
    """Uses the ChartFactory to turn analysis results into saved chart files."""

    def __init__(self, output_dir="outputs"):
        self.output_dir = output_dir

    def generate(self, chart_type, data, title, file_name):
        if not data:
            return None
        chart = ChartFactory.create_chart(chart_type, self.output_dir)
        return chart.generate(data, title, file_name)


# ===========================================================================
# Report Generator (textual summaries)
# ===========================================================================
class ReportGenerator:
    """Formats analysis results into readable command-line summaries."""

    def format_dict(self, title, data, value_label="Books"):
        lines = [f"\n=== {title} ==="]
        for key, value in data.items():
            lines.append(f"  {key}: {value} {value_label}")
        return "\n".join(lines)

    def format_missing_isbn(self, result):
        return (
            "\n=== Missing ISBN Analysis ==="
            f"\n  Total records analysed : {result['total_books']}"
            f"\n  Records with ISBN      : {result['present_isbn']}"
            f"\n  Missing ISBN records   : {result['missing_isbn']}"
            f"\n  Missing ISBN percentage: {result['missing_percentage']}%"
        )

    def format_year_language(self, result):
        lines = ["\n=== Books Published Per Year Categorised by Language ==="]
        for year, langs in result.items():
            detail = ", ".join(f"{lang}: {count}" for lang, count in langs.items())
            lines.append(f"  {year} -> {detail}")
        return "\n".join(lines)


# ===========================================================================
# 3.12  Application Facade  (Facade Pattern)
# ===========================================================================
class ApplicationFacade:
    """Simplified interface that coordinates the whole subsystem.

    The controller asks the facade to run an analysis; the facade loads,
    cleans, stores, analyses, reports and (optionally) charts. This hides
    internal complexity (abstraction) and reduces coupling (Dependency
    Inversion).
    """

    def __init__(self, dataset_path, output_dir="outputs"):
        self.loader = DatasetLoader(dataset_path)
        self.cleaner = DataCleaner()
        self.repository = BookRepository()
        self.report = ReportGenerator()
        self.charts = ChartGenerator(output_dir)
        self._prepared = False

    # ---- data preparation (runs once) ------------------------------------
    def prepare_data(self):
        raw_books = self.loader.load_books()
        cleaned = self.cleaner.clean_books(raw_books)
        self.repository.add_books(cleaned)
        self._prepared = True
        return self.repository.get_total_books()

    def _books(self):
        if not self._prepared:
            self.prepare_data()
        return self.repository.get_all_books()

    # ---- high-level analysis operations ----------------------------------
    def run_publication_trends(self):
        data = PublicationTrendAnalysis().analyse(self._books())
        print(self.report.format_dict("Publication Trends Over Time", data))
        path = self.charts.generate("line", data,
                                     "Publication Trends Over Time",
                                     "publication_trends.png")
        print(f"  [chart saved: {path}]")
        return data

    def run_top_authors(self):
        data = TopAuthorAnalysis().analyse(self._books())
        print(self.report.format_dict("Top 5 Most Prolific Authors", data))
        path = self.charts.generate("bar", data,
                                     "Top 5 Most Prolific Authors",
                                     "top_authors.png")
        print(f"  [chart saved: {path}]")
        return data

    def run_language_distribution(self):
        data = LanguageDistributionAnalysis().analyse(self._books())
        print(self.report.format_dict("Language Distribution", data))
        path = self.charts.generate("pie", data,
                                     "Language Distribution",
                                     "language_distribution.png")
        print(f"  [chart saved: {path}]")
        return data

    def run_publisher_analysis(self):
        data = PublisherAnalysis().analyse(self._books())
        print(self.report.format_dict("Books Published by Each Publisher", data))
        path = self.charts.generate("bar", data,
                                     "Books Published by Each Publisher",
                                     "publisher_analysis.png")
        print(f"  [chart saved: {path}]")
        return data

    def run_missing_isbn(self):
        data = MissingISBNAnalysis().analyse(self._books())
        print(self.report.format_missing_isbn(data))
        chart_data = {"With ISBN": data["present_isbn"],
                      "Missing ISBN": data["missing_isbn"]}
        path = self.charts.generate("bar", chart_data,
                                    "Missing ISBN Analysis",
                                    "missing_isbn.png")
        print(f"  [chart saved: {path}]")
        return data

    def run_year_language(self):
        data = YearLanguageAnalysis().analyse(self._books())
        print(self.report.format_year_language(data))
        # build a simple "total books per year" view for a readable chart
        chart_data = {year: sum(langs.values()) for year, langs in data.items()}
        path = self.charts.generate("bar", chart_data,
                                    "Books Per Year (all languages)",
                                    "year_language.png")
        print(f"  [chart saved: {path}]")
        return data


# ===========================================================================
# 3.1.13  Command-Line Interface Controller
# ===========================================================================
class CLIController:
    """Displays the menu, validates input and delegates to the facade.

    Separation of concerns: it only handles user interaction. All
    processing lives in the facade and the analysis/chart classes.
    """

    def __init__(self, facade):
        self.facade = facade
        self.menu = {
            "1": ("Publication Trends Over Time", self.facade.run_publication_trends),
            "2": ("Top 5 Most Prolific Authors", self.facade.run_top_authors),
            "3": ("Language Distribution", self.facade.run_language_distribution),
            "4": ("Books Published by Each Publisher", self.facade.run_publisher_analysis),
            "5": ("Missing ISBN Analysis", self.facade.run_missing_isbn),
            "6": ("Books Per Year Categorised by Language", self.facade.run_year_language),
        }

    def display_menu(self):
        print("\n" + "=" * 55)
        print("        DREAM BOOK SHOP - DATA ANALYSIS MENU")
        print("=" * 55)
        for key, (label, _) in self.menu.items():
            print(f"  {key}. {label}")
        print("  7. Run ALL analyses")
        print("  0. Exit")
        print("=" * 55)

    def run(self):
        total = self.facade.prepare_data()
        print(f"Dataset loaded and cleaned: {total} book records ready.")
        while True:
            self.display_menu()
            choice = input("Select an option (0-7): ").strip()
            if choice == "0":
                print("Exiting Dream Book Shop application. Goodbye.")
                break
            elif choice == "7":
                for _, action in self.menu.values():
                    action()
            elif choice in self.menu:
                self.menu[choice][1]()
            else:
                print("  Invalid selection. Please choose a number from 0 to 7.")


# ===========================================================================
# 3.1.14  Main Application Execution
# ===========================================================================
def main(dataset_path="datasets/books_sample.csv"):
    facade = ApplicationFacade(dataset_path)
    controller = CLIController(facade)
    controller.run()


if __name__ == "__main__":
    main()
