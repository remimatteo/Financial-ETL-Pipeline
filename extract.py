"""
Data extraction module - pulls data from Yahoo Finance
"""
import yfinance as yf
import pandas as pd
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class DataExtractor:
    """Extracts financial data from Yahoo Finance API"""

    def __init__(self, tickers, start_date, end_date):
        self.tickers = [t.strip().upper() for t in tickers]
        self.start_date = start_date
        self.end_date = end_date

    def extract_stock_data(self):
        """
        Extracts stock price data for specified tickers

        Returns:
            pd.DataFrame: Combined dataframe with all ticker data
        """
        logger.info(f"Extracting data for {len(self.tickers)} tickers from {self.start_date} to {self.end_date}")

        all_data = []
        failed_tickers = []

        for ticker in self.tickers:
            try:
                logger.info(f"Fetching data for {ticker}")
                stock = yf.Ticker(ticker)

                # Get historical data
                hist_data = stock.history(start=self.start_date, end=self.end_date)

                if hist_data.empty:
                    logger.warning(f"No data returned for {ticker}")
                    failed_tickers.append(ticker)
                    continue

                # Reset index to make Date a column
                hist_data = hist_data.reset_index()

                # Add ticker symbol
                hist_data['symbol'] = ticker

                # Get company info (if available)
                try:
                    info = stock.info
                    hist_data['company_name'] = info.get('longName', ticker)
                    hist_data['sector'] = info.get('sector', 'Unknown')
                    hist_data['industry'] = info.get('industry', 'Unknown')
                except:
                    hist_data['company_name'] = ticker
                    hist_data['sector'] = 'Unknown'
                    hist_data['industry'] = 'Unknown'

                all_data.append(hist_data)
                logger.info(f"Successfully extracted {len(hist_data)} records for {ticker}")

            except Exception as e:
                logger.error(f"Error extracting data for {ticker}: {str(e)}")
                failed_tickers.append(ticker)
                continue

        if failed_tickers:
            logger.warning(f"Failed to extract data for: {', '.join(failed_tickers)}")

        if not all_data:
            raise ValueError("No data extracted for any ticker")

        # Combine all dataframes
        combined_df = pd.concat(all_data, ignore_index=True)
        logger.info(f"Extraction complete: {len(combined_df)} total records")

        return combined_df

    def extract_ticker_info(self):
        """
        Extracts ticker metadata

        Returns:
            pd.DataFrame: Ticker information
        """
        ticker_info = []

        for ticker in self.tickers:
            try:
                stock = yf.Ticker(ticker)
                info = stock.info

                ticker_info.append({
                    'symbol': ticker,
                    'company_name': info.get('longName', ticker),
                    'sector': info.get('sector', 'Unknown'),
                    'industry': info.get('industry', 'Unknown')
                })
            except Exception as e:
                logger.warning(f"Could not get info for {ticker}: {str(e)}")
                ticker_info.append({
                    'symbol': ticker,
                    'company_name': ticker,
                    'sector': 'Unknown',
                    'industry': 'Unknown'
                })

        return pd.DataFrame(ticker_info)
