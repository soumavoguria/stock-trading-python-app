# Stock Trading Python App

A Python application that fetches stock ticker data from the Massive API and stores it in Snowflake or CSV format. Includes support for Windows Task Scheduler automation.

## Features

- **Stock Data Collection**: Fetches active stock tickers from the Massive API with pagination support
- **Rate Limit Handling**: Automatically retries and waits when API rate limits are exceeded
- **Snowflake Integration**: Writes collected ticker data directly to a Snowflake table
- **CSV Fallback**: Falls back to CSV export if Snowflake is unavailable
- **Scheduled Execution**: Supports Windows Task Scheduler for automated daily runs
- **Environment-based Configuration**: Uses `.env` for secure credential storage

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- Massive API key (https://api.massive.com)
- Snowflake account (optional, for direct database writes)

## Installation

1. **Clone the repository**
```bash
git clone https://github.com/soumavoguria/stock-trading-python-app.git
cd stock-trading-python-app
```

2. **Create a virtual environment**
```bash
python -m venv .venv
```

3. **Activate the virtual environment**
   - PowerShell:
     ```bash
     .venv\Scripts\Activate.ps1
     ```
   - Command Prompt:
     ```bash
     .venv\Scripts\activate
     ```

4. **Install dependencies**
```bash
pip install -r requirements.txt
```

## Configuration

1. **Create a `.env` file** in the project root with the following variables:

```env
# Massive API Configuration
POLYGON_API_KEY=your_api_key_here

# Snowflake Configuration (optional)
SNOWFLAKE_USER=your_snowflake_username
SNOWFLAKE_PASSWORD=your_snowflake_password
SNOWFLAKE_ACCOUNT=your_account_identifier
SNOWFLAKE_WAREHOUSE=your_warehouse_name
SNOWFLAKE_DATABASE=your_database_name
SNOWFLAKE_SCHEMA=your_schema_name
SNOWFLAKE_TABLE=stock_tickers
```

2. **Update the variables**:
   - `POLYGON_API_KEY`: Get from your Massive API account
   - `SNOWFLAKE_*`: Get from your Snowflake account details page

**Security Note**: Never commit `.env` to version control. It's already in `.gitignore`.

## Usage

### Manual Run

```bash
python script.py
```

The script will:
1. Fetch all active stock tickers from the Massive API
2. Handle pagination automatically
3. Insert data into Snowflake (if configured) or write to `tickers.csv`

### Output

- **Snowflake**: Inserts rows into the configured table with schema:
  - ticker, name, market, locale, primary_exchange, type, active, currency_name, cik, last_updated_utc, bus_dt

- **CSV**: Writes to `tickers.csv` with the same schema as above

### Automated Scheduling (Windows Task Scheduler)

1. Open Task Scheduler: `Win+R` → `taskschd.msc` → Enter

2. Create a new task:
   - Name: `StockDataFetcher`
   - Trigger: Daily at 9:30 AM (or your preferred time)
   - Action:
     - Program: `C:\Users\PC21\OneDrive\Documents\GitHub\stock-trading-python-app\.venv\Scripts\python.exe`
     - Arguments: `script.py`
     - Start in: `C:\Users\PC21\OneDrive\Documents\GitHub\stock-trading-python-app`

3. Test the task by right-clicking and selecting "Run"

4. Verify success by checking `tickers.csv` or querying your Snowflake table

## Project Structure

```
stock-trading-python-app/
├── script.py              # Main application script
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (not committed)
├── .gitignore            # Git ignore rules
├── .venv/                # Virtual environment
├── tickers.csv           # Output CSV (generated)
└── README.md             # This file
```

## Dependencies

- `requests`: HTTP client for API calls
- `python-dotenv`: Environment variable management
- `snowflake-connector-python`: Snowflake database connector

See `requirements.txt` for complete list.

## Error Handling

- **Rate Limit**: Automatically waits 60 seconds and retries
- **Missing API Key**: Exits with clear error message
- **Snowflake Connection Failure**: Falls back to CSV export
- **Missing Credentials**: Uses CSV as fallback

## Troubleshooting

### "POLYGON_API_KEY not set in environment/.env"
- Ensure `.env` file exists in project root
- Verify `POLYGON_API_KEY=your_key` is set correctly
- Reload the terminal after editing `.env`

### Snowflake connection errors
- Verify all `SNOWFLAKE_*` variables are set in `.env`
- Check Snowflake account identifier format (e.g., `TRHOKRG-KZ44477`)
- Ensure your Snowflake user has permission to create/write to the table

### Task Scheduler runs but no output
- Verify "Start in" path is set to project root
- Check Windows Event Viewer for task execution logs
- Ensure `.env` file is readable by the task execution account

## API Rate Limits

The Massive API has rate limits. The script:
- Detects rate limit responses (HTTP 429 or error message)
- Waits 60 seconds before retrying
- Continues processing after the wait

For high-volume requests, consider:
- Upgrading your Massive API plan
- Increasing the delay between requests in the code
- Running during off-peak hours

## Data Schema

Example ticker record:

```json
{
  "ticker": "AAPL",
  "name": "Apple Inc.",
  "market": "stocks",
  "locale": "us",
  "primary_exchange": "XNAS",
  "type": "CS",
  "active": true,
  "currency_name": "usd",
  "cik": "0000320193",
  "last_updated_utc": "2025-11-19T12:30:00Z",
  "bus_dt": "2025-11-19"
}
```

## Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Commit changes: `git commit -m "Description of changes"`
3. Push to branch: `git push origin feature/your-feature`
4. Open a Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Support

For issues or questions:
- Check the Troubleshooting section above
- Review the Massive API documentation
- Check Snowflake connector documentation

## Author

Soumavo Guria (soumavoguria)

## Changelog

### v1.0.0 (2025-11-19)
- Initial release
- Massive API integration
- Snowflake connector support
- CSV fallback functionality
- Windows Task Scheduler automation guide
