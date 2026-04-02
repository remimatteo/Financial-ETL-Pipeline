-- Financial Data ETL Pipeline Database Schema

-- Create database (run as superuser)
-- CREATE DATABASE financial_data;

-- Connect to the database
-- \c financial_data;

-- Drop tables if they exist (for clean setup)
DROP TABLE IF EXISTS stock_prices CASCADE;
DROP TABLE IF EXISTS tickers CASCADE;
DROP TABLE IF EXISTS etl_runs CASCADE;

-- Tickers table
CREATE TABLE tickers (
    ticker_id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) UNIQUE NOT NULL,
    company_name VARCHAR(255),
    sector VARCHAR(100),
    industry VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Stock prices table
CREATE TABLE stock_prices (
    price_id BIGSERIAL PRIMARY KEY,
    ticker_id INTEGER REFERENCES tickers(ticker_id),
    trade_date DATE NOT NULL,
    open_price DECIMAL(12, 4),
    high_price DECIMAL(12, 4),
    low_price DECIMAL(12, 4),
    close_price DECIMAL(12, 4),
    adj_close DECIMAL(12, 4),
    volume BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(ticker_id, trade_date)
);

-- ETL run tracking table
CREATE TABLE etl_runs (
    run_id SERIAL PRIMARY KEY,
    run_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) CHECK (status IN ('SUCCESS', 'FAILURE', 'RUNNING')),
    records_extracted INTEGER,
    records_loaded INTEGER,
    errors_count INTEGER DEFAULT 0,
    error_message TEXT,
    duration_seconds INTEGER
);

-- Create indexes for better query performance
CREATE INDEX idx_stock_prices_ticker ON stock_prices(ticker_id);
CREATE INDEX idx_stock_prices_date ON stock_prices(trade_date);
CREATE INDEX idx_stock_prices_ticker_date ON stock_prices(ticker_id, trade_date);
CREATE INDEX idx_tickers_symbol ON tickers(symbol);

-- Comments for documentation
COMMENT ON TABLE tickers IS 'Master list of stock tickers';
COMMENT ON TABLE stock_prices IS 'Daily OHLCV data for stocks';
COMMENT ON TABLE etl_runs IS 'ETL pipeline execution tracking';

-- Grant permissions (adjust username as needed)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO your_user;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO your_user;
