"""
Data transformation and validation module
"""
import pandas as pd
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class DataTransformer:
    """Transforms and validates financial data"""

    def __init__(self, data):
        self.data = data.copy()
        self.validation_errors = []

    def transform(self):
        """
        Main transformation pipeline

        Returns:
            pd.DataFrame: Transformed and validated data
        """
        logger.info("Starting data transformation")

        # Clean column names
        self.clean_column_names()

        # Validate data
        self.validate_data()

        # Handle missing values
        self.handle_missing_values()

        # Standardize data types
        self.standardize_types()

        # Calculate additional metrics
        self.calculate_metrics()

        # Remove duplicates
        self.remove_duplicates()

        logger.info(f"Transformation complete: {len(self.data)} records ready for loading")

        if self.validation_errors:
            logger.warning(f"Validation warnings: {len(self.validation_errors)}")
            for error in self.validation_errors[:5]:  # Log first 5
                logger.warning(error)

        return self.data

    def clean_column_names(self):
        """Standardize column names"""
        column_mapping = {
            'Date': 'trade_date',
            'Open': 'open_price',
            'High': 'high_price',
            'Low': 'low_price',
            'Close': 'close_price',
            'Adj Close': 'adj_close',
            'Volume': 'volume'
        }

        self.data = self.data.rename(columns=column_mapping)
        logger.info("Column names standardized")

    def validate_data(self):
        """Validate data quality"""
        initial_count = len(self.data)

        # Check for required columns
        required_cols = ['trade_date', 'symbol', 'open_price', 'close_price', 'volume']
        missing_cols = [col for col in required_cols if col not in self.data.columns]

        if missing_cols:
            raise ValueError(f"Missing required columns: {', '.join(missing_cols)}")

        # Validate price ranges (must be positive)
        price_cols = ['open_price', 'high_price', 'low_price', 'close_price', 'adj_close']
        for col in price_cols:
            if col in self.data.columns:
                invalid_prices = self.data[self.data[col] < 0]
                if len(invalid_prices) > 0:
                    self.validation_errors.append(f"Found {len(invalid_prices)} negative values in {col}")
                    self.data = self.data[self.data[col] >= 0]

        # Validate volume (must be non-negative)
        invalid_volume = self.data[self.data['volume'] < 0]
        if len(invalid_volume) > 0:
            self.validation_errors.append(f"Found {len(invalid_volume)} negative volume values")
            self.data = self.data[self.data['volume'] >= 0]

        # Validate high >= low
        if 'high_price' in self.data.columns and 'low_price' in self.data.columns:
            invalid_hl = self.data[self.data['high_price'] < self.data['low_price']]
            if len(invalid_hl) > 0:
                self.validation_errors.append(f"Found {len(invalid_hl)} records where high < low")
                self.data = self.data[self.data['high_price'] >= self.data['low_price']]

        removed = initial_count - len(self.data)
        if removed > 0:
            logger.warning(f"Removed {removed} invalid records during validation")

    def handle_missing_values(self):
        """Handle missing values appropriately"""
        initial_count = len(self.data)

        # Check missing values
        missing = self.data.isnull().sum()
        if missing.any():
            logger.info(f"Missing values found:\n{missing[missing > 0]}")

        # Drop rows with missing critical fields
        critical_fields = ['trade_date', 'symbol', 'close_price']
        self.data = self.data.dropna(subset=critical_fields)

        # For non-critical fields, we can fill with forward fill or specific values
        if 'volume' in self.data.columns:
            self.data['volume'] = self.data['volume'].fillna(0)

        removed = initial_count - len(self.data)
        if removed > 0:
            logger.warning(f"Removed {removed} records with missing critical values")

    def standardize_types(self):
        """Ensure proper data types"""
        # Convert date to datetime
        if 'trade_date' in self.data.columns:
            self.data['trade_date'] = pd.to_datetime(self.data['trade_date'])

        # Ensure numeric types
        numeric_cols = ['open_price', 'high_price', 'low_price', 'close_price', 'adj_close']
        for col in numeric_cols:
            if col in self.data.columns:
                self.data[col] = pd.to_numeric(self.data[col], errors='coerce')

        if 'volume' in self.data.columns:
            self.data['volume'] = pd.to_numeric(self.data['volume'], errors='coerce').fillna(0).astype('int64')

        # Ensure string type for symbol
        self.data['symbol'] = self.data['symbol'].astype(str).str.upper().str.strip()

        logger.info("Data types standardized")

    def calculate_metrics(self):
        """Calculate additional useful metrics"""
        # Daily price change
        self.data['price_change'] = self.data['close_price'] - self.data['open_price']

        # Daily return percentage
        self.data['return_pct'] = ((self.data['close_price'] - self.data['open_price']) /
                                   self.data['open_price'] * 100).round(4)

        logger.info("Additional metrics calculated")

    def remove_duplicates(self):
        """Remove duplicate records"""
        initial_count = len(self.data)

        # Remove duplicates based on symbol and trade_date
        self.data = self.data.drop_duplicates(subset=['symbol', 'trade_date'], keep='last')

        removed = initial_count - len(self.data)
        if removed > 0:
            logger.warning(f"Removed {removed} duplicate records")
