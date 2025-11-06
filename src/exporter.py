"""
Data Exporter Module
Exports meal data to CSV or JSON formats
"""

import os
import csv
import json
import logging
from typing import List, Dict, Any
from datetime import datetime


logger = logging.getLogger(__name__)


class DataExporter:
    """Exports meal data to various formats"""

    def __init__(self, output_dir: str = "./output"):
        """
        Initialize the exporter

        Args:
            output_dir: Directory to save exported files
        """
        self.output_dir = output_dir
        self._ensure_directory()

    def _ensure_directory(self):
        """Ensure the output directory exists"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            logger.info(f"Created output directory: {self.output_dir}")

    def export_to_csv(self, data: List[Dict[str, str]], filename: str = None) -> str:
        """
        Export data to CSV format

        Args:
            data: List of dictionaries to export
            filename: Optional custom filename

        Returns:
            Path to the exported CSV file
        """
        if not data:
            logger.warning("No data to export to CSV")
            return None

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meal_calendar_{timestamp}.csv"

        filepath = os.path.join(self.output_dir, filename)

        try:
            # Get field names from first entry
            fieldnames = list(data[0].keys())

            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)

            logger.info(f"Exported {len(data)} entries to CSV: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Failed to export to CSV: {e}")
            raise

    def export_to_json(self, data: List[Dict[str, Any]], filename: str = None) -> str:
        """
        Export data to JSON format

        Args:
            data: List of dictionaries to export
            filename: Optional custom filename

        Returns:
            Path to the exported JSON file
        """
        if not data:
            logger.warning("No data to export to JSON")
            return None

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meal_calendar_{timestamp}.json"

        filepath = os.path.join(self.output_dir, filename)

        try:
            with open(filepath, 'w', encoding='utf-8') as jsonfile:
                json.dump(data, jsonfile, indent=2, ensure_ascii=False)

            logger.info(f"Exported {len(data)} entries to JSON: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Failed to export to JSON: {e}")
            raise

    def export(self, data: List[Dict[str, Any]], format: str = "csv",
               filename: str = None) -> str:
        """
        Export data in the specified format

        Args:
            data: Data to export
            format: Export format ('csv' or 'json')
            filename: Optional custom filename

        Returns:
            Path to the exported file
        """
        if format.lower() == "csv":
            return self.export_to_csv(data, filename)
        elif format.lower() == "json":
            return self.export_to_json(data, filename)
        else:
            raise ValueError(f"Unsupported export format: {format}")

    def export_with_metadata(self, data: List[Dict[str, Any]],
                            metadata: Dict[str, Any],
                            format: str = "json",
                            filename: str = None) -> str:
        """
        Export data with additional metadata

        Args:
            data: Data to export
            metadata: Metadata dictionary (e.g., extraction date, source URL)
            format: Export format
            filename: Optional custom filename

        Returns:
            Path to the exported file
        """
        export_package = {
            "metadata": metadata,
            "data": data
        }

        if format.lower() == "json":
            return self.export_to_json(export_package, filename)
        else:
            logger.warning("Metadata export only supported for JSON, exporting data only")
            return self.export(data, format, filename)

    def generate_filename(self, month: int, year: int, format: str = "csv") -> str:
        """
        Generate a standardized filename for export

        Args:
            month: Month number
            year: Year
            format: File format extension

        Returns:
            Generated filename
        """
        month_str = str(month).zfill(2)
        return f"meal_calendar_{year}_{month_str}.{format}"
