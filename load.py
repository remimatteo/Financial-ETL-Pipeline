"""
Data loading module - loads data into PostgreSQL
"""
import psycopg2
from psycopg2.extras import execute_batch
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class DataLoader:
    """Loads transformed data into PostgreSQL database"""

    def __init__(self, config):
        self.config = config
        self.conn = None
        self.cursor = None

    def connect(self):
        """Establish database connection"""
        try:
            self.conn = psycopg2.connect(
                host=self.config.DB_HOST,
                port=self.config.DB_PORT,
                database=self.config.DB_NAME,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD
            )
            self.cursor = self.conn.cursor()
            logger.info("Database connection established")
        except Exception as e:
            logger.error(f"Database connection failed: {str(e)}")
            raise

    def disconnect(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        logger.info("Database connection closed")

    def load_tickers(self, ticker_df):
        """
        Load ticker metadata into tickers table

        Args:
            ticker_df: DataFrame with ticker information
        """
        logger.info(f"Loading {len(ticker_df)} tickers")

        insert_query = """
            INSERT INTO tickers (symbol, company_name, sector, industry)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (symbol)
            DO UPDATE SET
                company_name = EXCLUDED.company_name,
                sector = EXCLUDED.sector,
                industry = EXCLUDED.industry
        """

        data = [
            (row['symbol'], row['company_name'], row['sector'], row['industry'])
            for _, row in ticker_df.iterrows()
        ]

        try:
            execute_batch(self.cursor, insert_query, data)
            self.conn.commit()
            logger.info(f"Successfully loaded {len(data)} tickers")
        except Exception as e:
            self.conn.rollback()
            logger.error(f"Error loading tickers: {str(e)}")
            raise

    def load_stock_prices(self, price_df):
        """
        Load stock price data into stock_prices table

        Args:
            price_df: DataFrame with stock price data
        """
        logger.info(f"Loading {len(price_df)} price records")

        # First, get ticker_id mapping
        ticker_map = self._get_ticker_id_map()

        # Add ticker_id to dataframe
        price_df['ticker_id'] = price_df['symbol'].map(ticker_map)

        # Check for missing ticker_ids
        missing = price_df[price_df['ticker_id'].isna()]
        if len(missing) > 0:
            logger.warning(f"Found {len(missing)} records with unknown tickers")
            price_df = price_df[price_df['ticker_id'].notna()]

        insert_query = """
            INSERT INTO stock_prices
            (ticker_id, trade_date, open_price, high_price, low_price, close_price, adj_close, volume)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (ticker_id, trade_date)
            DO UPDATE SET
                open_price = EXCLUDED.open_price,
                high_price = EXCLUDED.high_price,
                low_price = EXCLUDED.low_price,
                close_price = EXCLUDED.close_price,
                adj_close = EXCLUDED.adj_close,
                volume = EXCLUDED.volume
        """

        data = [
            (
                int(row['ticker_id']),
                row['trade_date'].date(),
                float(row['open_price']) if pd.notna(row.get('open_price')) else None,
                float(row['high_price']) if pd.notna(row.get('high_price')) else None,
                float(row['low_price']) if pd.notna(row.get('low_price')) else None,
                float(row['close_price']),
                float(row['adj_close']) if pd.notna(row.get('adj_close')) else None,
                int(row['volume']) if pd.notna(row.get('volume')) else 0
            )
            for _, row in price_df.iterrows()
        ]

        try:
            # Batch insert for better performance
            execute_batch(self.cursor, insert_query, data, page_size=1000)
            self.conn.commit()
            logger.info(f"Successfully loaded {len(data)} price records")
            return len(data)
        except Exception as e:
            self.conn.rollback()
            logger.error(f"Error loading stock prices: {str(e)}")
            raise

    def log_etl_run(self, status, records_extracted, records_loaded, errors_count=0, error_message=None, duration_seconds=0):
        """
        Log ETL run information

        Args:
            status: SUCCESS, FAILURE, or RUNNING
            records_extracted: Number of records extracted
            records_loaded: Number of records loaded
            errors_count: Number of errors encountered
            error_message: Error message if failed
            duration_seconds: Duration of ETL run
        """
        insert_query = """
            INSERT INTO etl_runs (status, records_extracted, records_loaded, errors_count, error_message, duration_seconds)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING run_id
        """

        try:
            self.cursor.execute(
                insert_query,
                (status, records_extracted, records_loaded, errors_count, error_message, duration_seconds)
            )
            run_id = self.cursor.fetchone()[0]
            self.conn.commit()
            logger.info(f"ETL run logged with ID: {run_id}")
            return run_id
        except Exception as e:
            self.conn.rollback()
            logger.error(f"Error logging ETL run: {str(e)}")

    def _get_ticker_id_map(self):
        """Get mapping of ticker symbols to IDs"""
        self.cursor.execute("SELECT ticker_id, symbol FROM tickers")
        return {symbol: ticker_id for ticker_id, symbol in self.cursor.fetchall()}

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()


# Import pandas for type checking
import pandas as pd
