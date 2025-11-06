#!/usr/bin/env python3
"""
Example Usage Script
Demonstrates how to use the ETL modules programmatically
"""

import logging
from src.downloader import PDFDownloader
from src.extractor import MealExtractor
from src.transformer import HearthDataTransformer
from src.exporter import DataExporter

# Set up basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def example_full_workflow():
    """Example: Complete ETL workflow"""
    logger.info("Example: Full ETL Workflow")

    # 1. Download PDF
    pdf_url = "https://example.com/meal-calendar.pdf"
    downloader = PDFDownloader(pdf_url, "./downloads")

    # Check if we should download (within 3 days of next month)
    pdf_path = downloader.download_if_new_month(days_before=3)

    if pdf_path is None:
        logger.info("Not within download window")
        return

    # 2. Extract meals
    extractor = MealExtractor(pdf_path)
    meals = extractor.extract()
    date_info = extractor.get_month_year()

    logger.info(f"Extracted {len(meals)} meals")

    # 3. Transform data
    transformer = HearthDataTransformer(date_info['month'], date_info['year'])
    hearth_data = transformer.transform(meals)

    # 4. Export to CSV
    exporter = DataExporter("./output")
    csv_path = exporter.export_to_csv(hearth_data)

    logger.info(f"Exported to: {csv_path}")


def example_process_local_pdf():
    """Example: Process a local PDF file"""
    logger.info("Example: Process Local PDF")

    # Process an existing PDF
    pdf_path = "./downloads/sample_calendar.pdf"

    # Extract
    extractor = MealExtractor(pdf_path)
    meals = extractor.extract()
    date_info = extractor.get_month_year()

    # Show first few meals
    logger.info(f"First 3 meals:")
    for meal in meals[:3]:
        logger.info(f"  Day {meal['day']}: {meal['meal_name']}")

    # Transform
    transformer = HearthDataTransformer(date_info['month'], date_info['year'])
    hearth_data = transformer.transform(meals)

    # Export to JSON with metadata
    exporter = DataExporter("./output")
    metadata = {
        "source": pdf_path,
        "processed_at": "2025-01-15T10:00:00"
    }
    json_path = exporter.export_with_metadata(hearth_data, metadata, "json")

    logger.info(f"Exported to: {json_path}")


def example_custom_extraction():
    """Example: Custom extraction logic"""
    logger.info("Example: Custom Extraction")

    pdf_path = "./downloads/sample_calendar.pdf"

    # Create extractor
    extractor = MealExtractor(pdf_path)

    # Extract meals
    meals = extractor.extract()

    # Filter or modify meals
    filtered_meals = [
        meal for meal in meals
        if 'chicken' in meal['meal_name'].lower()
    ]

    logger.info(f"Found {len(filtered_meals)} chicken meals")

    # Custom transformation
    for meal in filtered_meals:
        # Add custom field
        meal['category'] = 'Poultry'

    # Export
    exporter = DataExporter("./output")
    exporter.export_to_json(filtered_meals, "chicken_meals.json")


def example_scheduling():
    """Example: Set up scheduling"""
    logger.info("Example: Scheduling")

    from src.scheduler import CalendarETLScheduler

    # Create scheduler (runs 3 days before each month at 9 AM)
    scheduler = CalendarETLScheduler(days_before_month=3, run_time="09:00")

    # Define job function
    def my_etl_job():
        logger.info("Running scheduled ETL job!")
        # Run your ETL logic here
        example_full_workflow()

    # Schedule the job
    scheduler.schedule_monthly_job(my_etl_job)

    # List scheduled jobs
    scheduler.list_jobs()

    # Start (this is blocking - runs forever)
    # scheduler.start()

    # Or run once immediately for testing
    scheduler.run_once_now(my_etl_job)


if __name__ == "__main__":
    # Run examples (comment/uncomment as needed)

    # Example 1: Full workflow
    # example_full_workflow()

    # Example 2: Process local PDF
    # example_process_local_pdf()

    # Example 3: Custom extraction
    # example_custom_extraction()

    # Example 4: Scheduling
    # example_scheduling()

    logger.info("See example_usage.py for different usage patterns")
    logger.info("Uncomment the example you want to run")
