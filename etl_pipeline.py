"""
Main ETL Pipeline Orchestrator
Extracts financial data, transforms it, and loads into PostgreSQL
"""
import argparse
import logging
import sys
from datetime import datetime
from config import Config
from extract import DataExtractor
from transform import DataTransformer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('etl_pipeline.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class ETLPipeline:
    """Main ETL Pipeline orchestrator"""

    def __init__(self, config):
        self.config = config
        self.start_time = None
        self.records_extracted = 0
        self.records_loaded = 0
        self.errors_count = 0

    def run(self, extract_only=False):
        """
        Execute the full ETL pipeline

        Args:
            extract_only: If True, only extract data without loading
        """
        self.start_time = datetime.now()
        logger.info("="*60)
        logger.info("ETL Pipeline Started")
        logger.info("="*60)

        try:
            # Validate configuration (skip DB validation for extract-only mode)
            if not extract_only:
                self.config.validate()
                logger.info(f"Configuration validated")
            else:
                logger.info(f"Extract-only mode: skipping database validation")
            logger.info(f"Tickers: {', '.join(self.config.TICKERS)}")
            logger.info(f"Date range: {self.config.START_DATE} to {self.config.END_DATE}")

            # EXTRACT
            logger.info("\n--- EXTRACT PHASE ---")
            extractor = DataExtractor(
                tickers=self.config.TICKERS,
                start_date=self.config.START_DATE,
                end_date=self.config.END_DATE
            )

            # Extract ticker info
            ticker_df = extractor.extract_ticker_info()
            logger.info(f"Extracted info for {len(ticker_df)} tickers")

            # Extract stock data
            stock_df = extractor.extract_stock_data()
            self.records_extracted = len(stock_df)
            logger.info(f"Extracted {self.records_extracted} stock price records")

            if extract_only:
                logger.info("Extract-only mode: Saving to CSV and exiting")
                stock_df.to_csv('extracted_data.csv', index=False)
                logger.info("Data saved to extracted_data.csv")
                return

            # TRANSFORM
            logger.info("\n--- TRANSFORM PHASE ---")
            transformer = DataTransformer(stock_df)
            transformed_df = transformer.transform()

            if transformer.validation_errors:
                self.errors_count = len(transformer.validation_errors)
                logger.warning(f"Transformation completed with {self.errors_count} validation warnings")

            # LOAD
            logger.info("\n--- LOAD PHASE ---")
            from load import DataLoader
            with DataLoader(self.config) as loader:
                # Load tickers first
                loader.load_tickers(ticker_df)

                # Load stock prices
                self.records_loaded = loader.load_stock_prices(transformed_df)

                # Log ETL run
                duration = int((datetime.now() - self.start_time).total_seconds())
                loader.log_etl_run(
                    status='SUCCESS',
                    records_extracted=self.records_extracted,
                    records_loaded=self.records_loaded,
                    errors_count=self.errors_count,
                    duration_seconds=duration
                )

            # Summary
            self._print_summary()

        except Exception as e:
            logger.error(f"ETL Pipeline failed: {str(e)}", exc_info=True)

            # Try to log failure
            try:
                duration = int((datetime.now() - self.start_time).total_seconds())
                with DataLoader(self.config) as loader:
                    loader.log_etl_run(
                        status='FAILURE',
                        records_extracted=self.records_extracted,
                        records_loaded=self.records_loaded,
                        errors_count=1,
                        error_message=str(e)[:500],
                        duration_seconds=duration
                    )
            except:
                pass

            raise

    def _print_summary(self):
        """Print pipeline execution summary"""
        duration = (datetime.now() - self.start_time).total_seconds()

        logger.info("\n" + "="*60)
        logger.info("ETL PIPELINE SUMMARY")
        logger.info("="*60)
        logger.info(f"Status: SUCCESS")
        logger.info(f"Duration: {duration:.2f} seconds")
        logger.info(f"Records Extracted: {self.records_extracted:,}")
        logger.info(f"Records Loaded: {self.records_loaded:,}")
        logger.info(f"Validation Warnings: {self.errors_count}")
        logger.info(f"Records/Second: {self.records_loaded/duration:.2f}")
        logger.info("="*60)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Financial Data ETL Pipeline')
    parser.add_argument('--extract-only', action='store_true',
                       help='Only extract data, do not load to database')
    parser.add_argument('--start-date', type=str,
                       help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end-date', type=str,
                       help='End date (YYYY-MM-DD)')
    parser.add_argument('--tickers', type=str,
                       help='Comma-separated list of ticker symbols')

    args = parser.parse_args()

    # Override config with command line args if provided
    if args.start_date:
        Config.START_DATE = args.start_date
    if args.end_date:
        Config.END_DATE = args.end_date
    if args.tickers:
        Config.TICKERS = args.tickers.split(',')

    # Run pipeline
    pipeline = ETLPipeline(Config)
    pipeline.run(extract_only=args.extract_only)


if __name__ == '__main__':
    main()
