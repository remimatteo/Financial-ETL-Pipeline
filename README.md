# Financial Data ETL Pipeline

A production-ready ETL (Extract, Transform, Load) pipeline that pulls financial market data from public APIs, validates and transforms it, and loads it into a PostgreSQL database.

## 📊 Demo Output

### Stock Price Trends
![Price Trends](images/price_trends.png)
*Historical price data for AAPL, MSFT, GOOGL, JPM, and BAC throughout 2024*

### Year-to-Date Performance Analysis
![Performance Comparison](images/performance_comparison.png)
*2024 YTD returns comparison showing which stocks outperformed*

### Trading Volume Analysis
![Volume Analysis](images/volume_analysis.png)
*Average daily trading volume by ticker*

### Sample of Extracted & Transformed Data
![Data Sample](images/data_sample.png)
*Clean, validated data ready for loading into the database*

## Features

- **Extract**: Pulls real-time and historical data from Yahoo Finance API
- **Transform**: Cleans, validates, and enriches data
- **Load**: Stores processed data in PostgreSQL with proper indexing
- **Data Quality**: Built-in validation checks and error handling
- **Logging**: Comprehensive logging for monitoring and debugging

## Use Cases

- Portfolio tracking and analysis
- Market data aggregation
- Automated reporting
- Data warehousing for financial applications

## Tech Stack

- **Python 3.8+**
- **PostgreSQL** - Data storage
- **yfinance** - Yahoo Finance API wrapper
- **pandas** - Data manipulation
- **psycopg2** - PostgreSQL adapter
- **python-dotenv** - Environment configuration

## Project Structure

```
financial-etl-pipeline/
├── etl_pipeline.py      # Main ETL orchestration
├── extract.py           # Data extraction logic
├── transform.py         # Data transformation and validation
├── load.py              # Database loading
├── config.py            # Configuration management
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variables template
├── schema.sql           # Database schema
└── README.md
```

## Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd financial-etl-pipeline
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up PostgreSQL database**
   ```bash
   psql -U postgres -f schema.sql
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

5. **Run the pipeline**
   ```bash
   python etl_pipeline.py
   ```

## Configuration

Edit `.env` file:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=financial_data
DB_USER=your_user
DB_PASSWORD=your_password
TICKERS=AAPL,MSFT,GOOGL,AMZN,TSLA
```

## Usage Examples

### Run full ETL pipeline
```bash
python etl_pipeline.py
```

### Extract data only
```bash
python etl_pipeline.py --extract-only
```

### Custom date range
```bash
python etl_pipeline.py --start-date 2024-01-01 --end-date 2024-12-31
```

## Data Quality Checks

- Missing value detection
- Data type validation
- Duplicate record prevention
- Price range validation
- Volume sanity checks

## Future Enhancements

- [ ] Add support for multiple data sources (Alpha Vantage, FRED)
- [ ] Implement incremental loading
- [ ] Add data quality dashboard
- [ ] Schedule automation with Apache Airflow
- [ ] Add unit tests and CI/CD pipeline

## Author

Built to demonstrate ETL pipeline design and data engineering best practices.

## License

MIT License
