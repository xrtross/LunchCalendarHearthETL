"""
PDF Downloader Module
Downloads meal calendar PDFs from specified URL
"""

import os
import logging
from datetime import datetime
from typing import Optional
import requests


logger = logging.getLogger(__name__)


class PDFDownloader:
    """Downloads PDF meal calendars from a URL"""

    def __init__(self, url: str, download_dir: str = "./downloads"):
        """
        Initialize the PDF downloader

        Args:
            url: URL to download the PDF from
            download_dir: Directory to save downloaded PDFs
        """
        self.url = url
        self.download_dir = download_dir
        self._ensure_directory()

    def _ensure_directory(self):
        """Ensure the download directory exists"""
        if not os.path.exists(self.download_dir):
            os.makedirs(self.download_dir)
            logger.info(f"Created download directory: {self.download_dir}")

    def download(self, filename: Optional[str] = None) -> str:
        """
        Download the PDF file

        Args:
            filename: Optional custom filename, otherwise generates timestamp-based name

        Returns:
            Path to the downloaded PDF file

        Raises:
            Exception: If download fails
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meal_calendar_{timestamp}.pdf"

        filepath = os.path.join(self.download_dir, filename)

        try:
            logger.info(f"Downloading PDF from: {self.url}")
            response = requests.get(self.url, timeout=30)
            response.raise_for_status()

            # Verify content type
            content_type = response.headers.get('Content-Type', '')
            if 'pdf' not in content_type.lower() and not self.url.endswith('.pdf'):
                logger.warning(f"Content-Type is '{content_type}', may not be a PDF")

            # Save the PDF
            with open(filepath, 'wb') as f:
                f.write(response.content)

            file_size = os.path.getsize(filepath)
            logger.info(f"Successfully downloaded PDF ({file_size} bytes) to: {filepath}")

            return filepath

        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to download PDF: {e}")
            raise
        except IOError as e:
            logger.error(f"Failed to save PDF: {e}")
            raise

    def download_if_new_month(self, days_before: int = 3) -> Optional[str]:
        """
        Download PDF only if we're within X days before the next month

        Args:
            days_before: Number of days before month start to download

        Returns:
            Path to downloaded PDF if downloaded, None otherwise
        """
        from dateutil.relativedelta import relativedelta

        now = datetime.now()
        next_month = (now + relativedelta(months=1)).replace(day=1)
        days_until_next_month = (next_month - now).days

        if days_until_next_month <= days_before:
            logger.info(f"Within {days_before} days of next month, downloading PDF")
            return self.download()
        else:
            logger.info(f"Not within download window ({days_until_next_month} days until next month)")
            return None
