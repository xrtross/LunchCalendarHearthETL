"""
PDF Extractor Module
Extracts meal information from PDF meal calendars
"""

import logging
import re
from typing import List, Dict, Any
from datetime import datetime
import pdfplumber


logger = logging.getLogger(__name__)


class MealExtractor:
    """Extracts meal information from PDF calendar files"""

    def __init__(self, pdf_path: str):
        """
        Initialize the meal extractor

        Args:
            pdf_path: Path to the PDF file to extract from
        """
        self.pdf_path = pdf_path
        self.meals = []

    def extract(self) -> List[Dict[str, Any]]:
        """
        Extract meal information from the PDF

        Returns:
            List of dictionaries containing meal information
            Each dictionary contains: day, meal_name, ingredients, notes
        """
        logger.info(f"Extracting meals from PDF: {self.pdf_path}")

        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                # Extract text from all pages
                full_text = ""
                for page_num, page in enumerate(pdf.pages, 1):
                    logger.debug(f"Processing page {page_num}")
                    text = page.extract_text()
                    if text:
                        full_text += text + "\n"

                # Try to extract tables (common in calendar PDFs)
                for page in pdf.pages:
                    tables = page.extract_tables()
                    if tables:
                        for table in tables:
                            self._process_table(table)

                # If no tables found, try text-based extraction
                if not self.meals:
                    logger.info("No tables found, attempting text-based extraction")
                    self._extract_from_text(full_text)

            logger.info(f"Extracted {len(self.meals)} meal entries")
            return self.meals

        except Exception as e:
            logger.error(f"Failed to extract meals from PDF: {e}")
            raise

    def _process_table(self, table: List[List[str]]):
        """
        Process a table extracted from the PDF

        Args:
            table: 2D list representing the table
        """
        if not table:
            return

        # Try to identify column structure
        # Common patterns: Day | Meal | Ingredients
        #                  Date | Breakfast | Lunch | Dinner
        #                  Day | Menu Item | Details

        headers = table[0] if table else []
        logger.debug(f"Table headers: {headers}")

        for row_idx, row in enumerate(table[1:], 1):
            if not row or all(cell is None or str(cell).strip() == '' for cell in row):
                continue

            try:
                meal_entry = self._parse_table_row(headers, row, row_idx)
                if meal_entry:
                    self.meals.append(meal_entry)
            except Exception as e:
                logger.warning(f"Failed to parse table row {row_idx}: {e}")

    def _parse_table_row(self, headers: List[str], row: List[str], row_idx: int) -> Dict[str, Any]:
        """
        Parse a single table row into a meal entry

        Args:
            headers: Column headers
            row: Row data
            row_idx: Row index for logging

        Returns:
            Dictionary with meal information or None
        """
        # Clean the row data
        row_data = [str(cell).strip() if cell else "" for cell in row]

        # Try to identify day/date column
        day = None
        meal_name = ""
        ingredients = ""
        notes = ""

        # Look for date patterns
        for i, cell in enumerate(row_data):
            if self._is_date_or_day(cell):
                day = self._normalize_day(cell)
                break

        # If we have headers, use them to map columns
        if headers and len(headers) == len(row_data):
            data_dict = dict(zip(headers, row_data))

            # Try common header names
            for key, value in data_dict.items():
                key_lower = str(key).lower().strip()

                if any(d in key_lower for d in ['day', 'date', 'día']):
                    day = self._normalize_day(value)
                elif any(m in key_lower for m in ['meal', 'menu', 'food', 'comida', 'plato']):
                    meal_name = value
                elif any(i in key_lower for i in ['ingredient', 'component', 'ingrediente']):
                    ingredients = value
                elif any(n in key_lower for n in ['note', 'detail', 'description', 'nota']):
                    notes = value

        # Fallback: assume first column is day, second is meal
        if not day and row_data:
            day = self._normalize_day(row_data[0])
        if not meal_name and len(row_data) > 1:
            meal_name = row_data[1]
        if not ingredients and len(row_data) > 2:
            ingredients = row_data[2]

        if day and meal_name:
            return {
                "day": day,
                "meal_name": meal_name,
                "ingredients": ingredients,
                "notes": notes,
                "raw_row": row_data
            }

        return None

    def _extract_from_text(self, text: str):
        """
        Extract meals from plain text when tables aren't available

        Args:
            text: Full text extracted from PDF
        """
        # Split by lines and look for patterns
        lines = text.split('\n')

        current_day = None
        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check if this line contains a day/date
            if self._is_date_or_day(line):
                current_day = self._normalize_day(line)
                continue

            # If we have a current day, treat subsequent non-empty lines as meals
            if current_day:
                # Simple heuristic: lines that look like meal descriptions
                if len(line) > 10 and not self._is_date_or_day(line):
                    self.meals.append({
                        "day": current_day,
                        "meal_name": line,
                        "ingredients": "",
                        "notes": "",
                        "raw_row": [current_day, line]
                    })

    def _is_date_or_day(self, text: str) -> bool:
        """
        Check if text represents a date or day

        Args:
            text: Text to check

        Returns:
            True if text appears to be a date or day
        """
        if not text:
            return False

        text = str(text).strip()

        # Check for numeric day (1-31)
        if re.match(r'^\d{1,2}$', text):
            day = int(text)
            return 1 <= day <= 31

        # Check for date patterns (MM/DD, DD/MM, DD-MM, etc.)
        if re.search(r'\d{1,2}[/-]\d{1,2}', text):
            return True

        # Check for day names
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday',
                'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']
        if any(day in text.lower() for day in days):
            return True

        return False

    def _normalize_day(self, text: str) -> str:
        """
        Normalize day representation to a consistent format

        Args:
            text: Text representing a day

        Returns:
            Normalized day string
        """
        text = str(text).strip()

        # Try to extract just the day number
        match = re.search(r'\d{1,2}', text)
        if match:
            return match.group(0)

        return text

    def get_month_year(self) -> Dict[str, int]:
        """
        Try to extract the month and year from the PDF

        Returns:
            Dictionary with 'month' and 'year' keys
        """
        # Default to current date
        now = datetime.now()
        result = {"month": now.month, "year": now.year}

        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                # Check first page for month/year
                if pdf.pages:
                    text = pdf.pages[0].extract_text()

                    # Look for month names
                    months = {
                        'january': 1, 'february': 2, 'march': 3, 'april': 4,
                        'may': 5, 'june': 6, 'july': 7, 'august': 8,
                        'september': 9, 'october': 10, 'november': 11, 'december': 12,
                        'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4,
                        'mayo': 5, 'junio': 6, 'julio': 7, 'agosto': 8,
                        'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12
                    }

                    for month_name, month_num in months.items():
                        if month_name in text.lower():
                            result['month'] = month_num
                            break

                    # Look for year (4 digits)
                    year_match = re.search(r'\b(20\d{2})\b', text)
                    if year_match:
                        result['year'] = int(year_match.group(1))

        except Exception as e:
            logger.warning(f"Could not extract month/year from PDF: {e}")

        logger.info(f"Detected month/year: {result['month']}/{result['year']}")
        return result
