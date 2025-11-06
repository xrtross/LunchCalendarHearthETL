"""
Data Transformer Module
Transforms extracted meal data into Hearth Helper format
"""

import logging
from typing import List, Dict, Any
from datetime import datetime


logger = logging.getLogger(__name__)


class HearthDataTransformer:
    """Transforms meal data into Hearth Helper compatible format"""

    def __init__(self, month: int, year: int):
        """
        Initialize the transformer

        Args:
            month: Month number (1-12)
            year: Year (e.g., 2025)
        """
        self.month = month
        self.year = year

    def transform(self, meals: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """
        Transform meal data into Hearth Helper format: Month, Day, Meal

        Args:
            meals: List of meal dictionaries from extractor

        Returns:
            List of dictionaries with Month, Day, Meal keys
        """
        logger.info(f"Transforming {len(meals)} meals for {self.month}/{self.year}")

        transformed = []

        for meal in meals:
            try:
                transformed_meal = self._transform_meal(meal)
                if transformed_meal:
                    transformed.append(transformed_meal)
            except Exception as e:
                logger.warning(f"Failed to transform meal: {e}, data: {meal}")

        logger.info(f"Successfully transformed {len(transformed)} meals")
        return transformed

    def _transform_meal(self, meal: Dict[str, Any]) -> Dict[str, str]:
        """
        Transform a single meal entry

        Args:
            meal: Meal dictionary from extractor

        Returns:
            Dictionary with Month, Day, Meal keys
        """
        # Extract day number
        day = self._extract_day_number(meal.get('day', ''))

        if not day:
            logger.warning(f"Could not extract day from: {meal.get('day')}")
            return None

        # Build the meal description
        meal_description = self._build_meal_description(meal)

        if not meal_description:
            logger.warning(f"Empty meal description for day {day}")
            return None

        # Get month name
        month_name = self._get_month_name(self.month)

        return {
            "Month": month_name,
            "Day": str(day),
            "Meal": meal_description
        }

    def _extract_day_number(self, day_text: str) -> int:
        """
        Extract numeric day from day text

        Args:
            day_text: Text containing day information

        Returns:
            Day number (1-31) or None
        """
        import re

        if not day_text:
            return None

        # Try to parse as integer directly
        try:
            day = int(str(day_text).strip())
            if 1 <= day <= 31:
                return day
        except ValueError:
            pass

        # Try to extract first number
        match = re.search(r'\d{1,2}', str(day_text))
        if match:
            day = int(match.group(0))
            if 1 <= day <= 31:
                return day

        return None

    def _build_meal_description(self, meal: Dict[str, Any]) -> str:
        """
        Build a complete meal description from meal components

        Args:
            meal: Meal dictionary

        Returns:
            Complete meal description string
        """
        parts = []

        # Add meal name
        meal_name = meal.get('meal_name', '').strip()
        if meal_name:
            parts.append(meal_name)

        # Add ingredients if available
        ingredients = meal.get('ingredients', '').strip()
        if ingredients and ingredients != meal_name:
            parts.append(f"({ingredients})")

        # Add notes if available
        notes = meal.get('notes', '').strip()
        if notes and notes not in [meal_name, ingredients]:
            parts.append(f"- {notes}")

        return ' '.join(parts)

    def _get_month_name(self, month: int) -> str:
        """
        Get month name from month number

        Args:
            month: Month number (1-12)

        Returns:
            Month name
        """
        months = [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]

        if 1 <= month <= 12:
            return months[month - 1]

        return f"Month{month}"

    def validate_transformed_data(self, data: List[Dict[str, str]]) -> bool:
        """
        Validate that transformed data is in correct format

        Args:
            data: Transformed data to validate

        Returns:
            True if valid, False otherwise
        """
        required_keys = {"Month", "Day", "Meal"}

        for i, entry in enumerate(data):
            # Check all required keys present
            if not all(key in entry for key in required_keys):
                logger.error(f"Entry {i} missing required keys: {entry}")
                return False

            # Check day is valid number
            try:
                day = int(entry["Day"])
                if not 1 <= day <= 31:
                    logger.error(f"Entry {i} has invalid day: {day}")
                    return False
            except ValueError:
                logger.error(f"Entry {i} has non-numeric day: {entry['Day']}")
                return False

            # Check meal is non-empty
            if not entry["Meal"].strip():
                logger.error(f"Entry {i} has empty meal")
                return False

        logger.info("Transformed data validation passed")
        return True
