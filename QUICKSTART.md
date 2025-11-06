# Quick Start Guide

Get up and running with Lunch Calendar Hearth ETL in 5 minutes.

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Configure Your PDF URL

Edit `config.yaml` and replace the example URL with your actual meal calendar PDF URL:

```yaml
pdf_url: "https://your-school-or-cafeteria.com/meal-calendar.pdf"
```

## 3. Test with a Sample PDF (Optional)

If you have a sample PDF to test with:

```bash
python main.py --mode test --pdf /path/to/your/sample.pdf
```

This will process the PDF and show you the extracted data without downloading anything.

## 4. Run Once

Process the current month's calendar:

```bash
python main.py --mode run
```

Check the `output/` directory for your exported CSV file!

## 5. Set Up Automatic Scheduling (Optional)

To run automatically 2-3 days before each month:

```bash
python main.py --mode schedule
```

Keep this running in the background, or set up as a system service.

## Example Output

After running, you'll find a CSV file in `output/` like:

```csv
Month,Day,Meal
January,1,Grilled Chicken (with vegetables)
January,2,Pasta Primavera (tomatoes, basil, garlic)
January,3,Beef Tacos (lettuce, cheese, salsa)
```

Import this directly into Hearth Helper!

## Troubleshooting

**Problem**: "No meals extracted"
- Check that your PDF has a table structure
- Try opening the PDF manually to verify it downloaded correctly
- Use `--log-level DEBUG` to see detailed extraction logs

**Problem**: "Connection error"
- Verify the PDF URL is accessible
- Check your internet connection
- Make sure the URL ends with `.pdf` or returns PDF content

**Problem**: "Module not found"
- Make sure you ran `pip install -r requirements.txt`
- Verify you're using Python 3.8+

## Next Steps

- Review the full [README.md](README.md) for advanced configuration
- Customize extraction logic in `src/extractor.py` for your specific PDF format
- Set up email notifications (see roadmap)
- Schedule with cron or systemd for production use

## Need Help?

Open an issue on the repository with:
- Your Python version: `python --version`
- Error messages from logs
- Sample PDF (if possible) or description of PDF structure
