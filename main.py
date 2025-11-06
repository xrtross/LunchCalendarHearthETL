#!/usr/bin/env python3
"""
Lunch Calendar Hearth ETL
Main entry point for the meal calendar extraction and processing system
"""

import os
import sys
import logging
import argparse
from datetime import datetime
import yaml

from src.downloader import PDFDownloader
from src.extractor import MealExtractor
from src.transformer import HearthDataTransformer
from src.exporter import DataExporter
from src.scheduler import CalendarETLScheduler


def setup_logging(log_level: str = "INFO", log_file: str = None):
    """
    Set up logging configuration

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Optional log file path
    """
    # Create logs directory if using log file
    if log_file:
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)

    # Configure logging
    handlers = [logging.StreamHandler(sys.stdout)]
    if log_file:
        handlers.append(logging.FileHandler(log_file))

    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=handlers
    )


def load_config(config_path: str = "config.yaml") -> dict:
    """
    Load configuration from YAML file

    Args:
        config_path: Path to config file

    Returns:
        Configuration dictionary
    """
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logging.info(f"Loaded configuration from {config_path}")
        return config
    except FileNotFoundError:
        logging.warning(f"Config file not found: {config_path}, using defaults")
        return {}
    except Exception as e:
        logging.error(f"Failed to load config: {e}")
        raise


def run_etl_process(config: dict, pdf_path: str = None):
    """
    Run the complete ETL process

    Args:
        config: Configuration dictionary
        pdf_path: Optional path to existing PDF (skips download if provided)
    """
    logger = logging.getLogger(__name__)
    logger.info("=" * 50)
    logger.info("Starting Meal Calendar ETL Process")
    logger.info("=" * 50)

    try:
        # Step 1: Download PDF (if not provided)
        if pdf_path is None:
            pdf_url = config.get('pdf_url', '')
            if not pdf_url or pdf_url == 'https://example.com/meal-calendar.pdf':
                logger.error("PDF URL not configured. Please update config.yaml with the actual URL.")
                return

            download_dir = config.get('pdf_processing', {}).get('download_dir', './downloads')
            downloader = PDFDownloader(pdf_url, download_dir)

            # Check if we should download based on date
            days_before = config.get('schedule', {}).get('days_before_month', 3)
            pdf_path = downloader.download_if_new_month(days_before)

            if pdf_path is None:
                logger.info("Not within download window. Exiting.")
                return
        else:
            logger.info(f"Using provided PDF: {pdf_path}")

        # Step 2: Extract meal data from PDF
        logger.info("Extracting meal data from PDF...")
        extractor = MealExtractor(pdf_path)
        meals = extractor.extract()

        if not meals:
            logger.warning("No meals extracted from PDF")
            return

        # Get month/year from PDF
        date_info = extractor.get_month_year()
        month = date_info['month']
        year = date_info['year']

        logger.info(f"Extracted {len(meals)} meals for {month}/{year}")

        # Step 3: Transform data for Hearth Helper
        logger.info("Transforming data for Hearth Helper...")
        transformer = HearthDataTransformer(month, year)
        transformed_data = transformer.transform(meals)

        # Validate transformed data
        if not transformer.validate_transformed_data(transformed_data):
            logger.error("Data validation failed")
            return

        # Step 4: Export data
        logger.info("Exporting data...")
        output_config = config.get('output', {})
        output_dir = output_config.get('output_dir', './output')
        output_format = output_config.get('format', 'csv')

        exporter = DataExporter(output_dir)

        # Generate filename
        filename = exporter.generate_filename(month, year, output_format)

        # Export with metadata
        metadata = {
            "extraction_date": datetime.now().isoformat(),
            "source_pdf": os.path.basename(pdf_path),
            "month": month,
            "year": year,
            "total_entries": len(transformed_data)
        }

        if output_format == 'json':
            output_path = exporter.export_with_metadata(transformed_data, metadata, output_format, filename)
        else:
            output_path = exporter.export(transformed_data, output_format, filename)

        logger.info("=" * 50)
        logger.info(f"ETL Process Complete!")
        logger.info(f"Output file: {output_path}")
        logger.info(f"Total meals processed: {len(transformed_data)}")
        logger.info("=" * 50)

    except Exception as e:
        logger.error(f"ETL process failed: {e}", exc_info=True)
        raise


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Lunch Calendar Hearth ETL - Automated meal calendar processor"
    )
    parser.add_argument(
        '--config',
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    parser.add_argument(
        '--mode',
        choices=['run', 'schedule', 'test'],
        default='run',
        help='Execution mode: run (once), schedule (continuous), test (with sample PDF)'
    )
    parser.add_argument(
        '--pdf',
        help='Path to PDF file (for testing, skips download)'
    )
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Logging level'
    )

    args = parser.parse_args()

    # Load configuration
    config = load_config(args.config)

    # Set up logging
    log_config = config.get('logging', {})
    log_level = args.log_level or log_config.get('level', 'INFO')
    log_file = log_config.get('log_file')
    setup_logging(log_level, log_file)

    logger = logging.getLogger(__name__)

    # Execute based on mode
    if args.mode == 'run':
        logger.info("Running ETL process once")
        run_etl_process(config, args.pdf)

    elif args.mode == 'schedule':
        logger.info("Starting scheduled ETL process")
        schedule_config = config.get('schedule', {})
        days_before = schedule_config.get('days_before_month', 3)
        run_time = schedule_config.get('run_time', '09:00')

        scheduler = CalendarETLScheduler(days_before, run_time)

        # Create job function with config
        def etl_job():
            run_etl_process(config)

        scheduler.schedule_monthly_job(etl_job)
        scheduler.list_jobs()
        scheduler.start()

    elif args.mode == 'test':
        logger.info("Running in test mode")
        if not args.pdf:
            logger.error("Test mode requires --pdf argument with path to sample PDF")
            sys.exit(1)
        run_etl_process(config, args.pdf)


if __name__ == "__main__":
    main()
