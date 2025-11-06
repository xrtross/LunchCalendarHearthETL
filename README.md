# Lunch Calendar Hearth ETL

An automated ETL (Extract, Transform, Load) application that downloads PDF meal calendars, extracts daily meal information, and exports the data in a format compatible with Hearth Helper.

## Features

- **Automated PDF Download**: Downloads meal calendar PDFs from a configured URL
- **Smart Scheduling**: Runs automatically 2-3 days before each month starts
- **Intelligent Extraction**: Extracts meal names, ingredients, and other details from PDF tables and text
- **Hearth Helper Format**: Exports data in the format required by Hearth Helper (Month, Day, Meal)
- **Multiple Export Formats**: Supports CSV and JSON output
- **Configurable**: Easy-to-use YAML configuration file
- **Logging**: Comprehensive logging for monitoring and debugging

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd LunchCalendarHearthETL
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure the application:
```bash
# Edit config.yaml and set your PDF URL
nano config.yaml
```

Update the `pdf_url` field with the actual URL of your meal calendar PDF:
```yaml
pdf_url: "https://your-actual-url.com/meal-calendar.pdf"
```

## Configuration

Edit `config.yaml` to customize the application:

```yaml
# PDF Calendar URL
pdf_url: "https://example.com/meal-calendar.pdf"

# Schedule Configuration
schedule:
  days_before_month: 3  # Run 3 days before each month
  run_time: "09:00"     # Run at 9:00 AM

# Output Configuration
output:
  output_dir: "./output"
  format: "csv"  # or "json"
  filename_pattern: "meal_calendar_{year}_{month}"

# PDF Processing
pdf_processing:
  download_dir: "./downloads"
  keep_pdfs: true  # Keep downloaded PDFs

# Logging
logging:
  level: "INFO"
  log_file: "./logs/calendar_etl.log"
```

## Usage

### Run Once (Manual)

Process the meal calendar immediately:

```bash
python main.py --mode run
```

### Run with Test PDF

Test the extraction with a local PDF file:

```bash
python main.py --mode test --pdf path/to/sample.pdf
```

### Scheduled Mode

Run continuously and process calendars automatically 2-3 days before each month:

```bash
python main.py --mode schedule
```

This will keep the application running and execute the ETL process at the configured time when within the download window.

### Command Line Options

```bash
python main.py [options]

Options:
  --config PATH        Path to configuration file (default: config.yaml)
  --mode MODE          Execution mode: run, schedule, or test
  --pdf PATH           Path to PDF file (for testing)
  --log-level LEVEL    Logging level: DEBUG, INFO, WARNING, ERROR
```

## Output Format

The application exports data in the following format for Hearth Helper:

### CSV Format
```csv
Month,Day,Meal
January,1,Grilled Chicken (with vegetables)
January,2,Pasta Primavera (tomatoes, basil, garlic)
```

### JSON Format
```json
{
  "metadata": {
    "extraction_date": "2025-01-15T09:00:00",
    "source_pdf": "meal_calendar_202501.pdf",
    "month": 1,
    "year": 2025,
    "total_entries": 31
  },
  "data": [
    {
      "Month": "January",
      "Day": "1",
      "Meal": "Grilled Chicken (with vegetables)"
    },
    {
      "Month": "January",
      "Day": "2",
      "Meal": "Pasta Primavera (tomatoes, basil, garlic)"
    }
  ]
}
```

## Project Structure

```
LunchCalendarHearthETL/
├── main.py              # Main entry point
├── config.yaml          # Configuration file
├── requirements.txt     # Python dependencies
├── src/
│   ├── __init__.py
│   ├── downloader.py    # PDF download module
│   ├── extractor.py     # PDF parsing and extraction
│   ├── transformer.py   # Data transformation
│   ├── exporter.py      # Data export (CSV/JSON)
│   └── scheduler.py     # Scheduling logic
├── downloads/           # Downloaded PDFs (created automatically)
├── output/              # Exported data files (created automatically)
├── logs/                # Log files (created automatically)
└── README.md
```

## How It Works

1. **Download**: The application downloads the PDF meal calendar from the configured URL
2. **Extract**: Parses the PDF to extract meal information using table detection and text analysis
3. **Transform**: Converts extracted data into Hearth Helper format (Month, Day, Meal)
4. **Export**: Saves the data to CSV or JSON file in the output directory

### Scheduling Logic

When running in scheduled mode:
- The application checks daily at the configured time
- If within 2-3 days before the start of next month, it runs the ETL process
- Otherwise, it waits until the next check

## Logging

Logs are written to both console and file (if configured). Log levels:

- **DEBUG**: Detailed information for debugging
- **INFO**: General information about process execution
- **WARNING**: Warning messages for potential issues
- **ERROR**: Error messages for failures

View logs:
```bash
tail -f logs/calendar_etl.log
```

## Troubleshooting

### No meals extracted
- Check that the PDF URL is correct and accessible
- Verify the PDF contains a table structure
- Try test mode with a local PDF: `python main.py --mode test --pdf sample.pdf`
- Increase log level to DEBUG: `python main.py --log-level DEBUG`

### PDF download fails
- Verify the URL in config.yaml is correct
- Check network connectivity
- Ensure the URL points to a direct PDF download

### Schedule not running
- Verify the run_time format in config.yaml (24-hour format: "HH:MM")
- Check that you're within the execution window (2-3 days before next month)
- Review logs for scheduling information

## Development

### Running Tests

Create a sample PDF and test extraction:
```bash
python main.py --mode test --pdf examples/sample_calendar.pdf
```

### Adding Custom Extraction Logic

Edit `src/extractor.py` to customize the PDF parsing logic for your specific calendar format.

### Modifying Output Format

Edit `src/transformer.py` to change how data is formatted for export.

## Dependencies

- **pdfplumber**: PDF parsing and table extraction
- **requests**: HTTP downloads
- **APScheduler**: Job scheduling
- **pandas**: Data manipulation
- **PyYAML**: Configuration file parsing

See `requirements.txt` for complete list with versions.

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or contributions, please open an issue on the repository.

## Roadmap

- [ ] Email notifications on successful/failed runs
- [ ] Support for multiple PDF sources
- [ ] Web dashboard for monitoring
- [ ] Docker containerization
- [ ] Database storage option
- [ ] API endpoint for data retrieval
