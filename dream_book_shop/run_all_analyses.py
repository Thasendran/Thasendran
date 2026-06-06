"""
run_all_analyses.py
-------------------
Convenience script that runs every analysis once and generates all charts,
without the interactive menu. Useful for collecting output/chart evidence
(screenshots) for the program report.
"""

from dream_book_shop_app import ApplicationFacade

facade = ApplicationFacade("datasets/books_sample.csv")
total = facade.prepare_data()
print(f"Dataset loaded and cleaned: {total} book records ready.")

facade.run_publication_trends()
facade.run_top_authors()
facade.run_language_distribution()
facade.run_publisher_analysis()
facade.run_missing_isbn()
facade.run_year_language()

print("\nAll analyses complete. Charts saved in the 'outputs' folder.")
