"""
Data Visualization Script
Creates charts from extracted financial data
"""
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import os

# Set style
plt.style.use('seaborn-v0_8-darkgrid')

def load_data(filename='extracted_data.csv'):
    """Load the extracted data"""
    df = pd.read_csv(filename)
    df['Date'] = pd.to_datetime(df['Date'])
    # Rename columns for easier access
    df = df.rename(columns={
        'Date': 'trade_date',
        'Open': 'open_price',
        'Close': 'close_price',
        'Volume': 'volume'
    })
    return df

def create_price_trends(df, output_file='images/price_trends.png'):
    """Create stock price trends chart"""
    fig, ax = plt.subplots(figsize=(14, 8))

    for ticker in df['symbol'].unique():
        ticker_data = df[df['symbol'] == ticker].sort_values('trade_date')
        ax.plot(ticker_data['trade_date'], ticker_data['close_price'],
                label=ticker, linewidth=2, alpha=0.8)

    ax.set_title('Stock Price Trends - 2024', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax.set_ylabel('Close Price ($)', fontsize=12, fontweight='bold')
    ax.legend(loc='upper left', fontsize=11, framealpha=0.9)
    ax.grid(True, alpha=0.3)

    # Format x-axis
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"[OK] Price trends chart saved: {output_file}")
    plt.close()

def create_volume_analysis(df, output_file='images/volume_analysis.png'):
    """Create volume analysis chart"""
    fig, ax = plt.subplots(figsize=(14, 7))

    # Calculate average volume per ticker
    avg_volume = df.groupby('symbol')['volume'].mean().sort_values(ascending=False)

    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    bars = ax.bar(avg_volume.index, avg_volume.values / 1_000_000, color=colors, alpha=0.8)

    ax.set_title('Average Daily Trading Volume - 2024', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('Stock Ticker', fontsize=12, fontweight='bold')
    ax.set_ylabel('Volume (Millions)', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')

    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}M',
                ha='center', va='bottom', fontsize=10, fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"[OK] Volume analysis chart saved: {output_file}")
    plt.close()

def create_performance_comparison(df, output_file='images/performance_comparison.png'):
    """Create year-to-date performance comparison"""
    fig, ax = plt.subplots(figsize=(14, 7))

    performance = []
    for ticker in df['symbol'].unique():
        ticker_data = df[df['symbol'] == ticker].sort_values('trade_date')
        start_price = ticker_data.iloc[0]['close_price']
        end_price = ticker_data.iloc[-1]['close_price']
        pct_change = ((end_price - start_price) / start_price) * 100
        performance.append({'Ticker': ticker, 'Return': pct_change})

    perf_df = pd.DataFrame(performance).sort_values('Return', ascending=False)

    colors = ['green' if x > 0 else 'red' for x in perf_df['Return']]
    bars = ax.barh(perf_df['Ticker'], perf_df['Return'], color=colors, alpha=0.7)

    ax.set_title('2024 Year-to-Date Performance (%)', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('Return (%)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Stock Ticker', fontsize=12, fontweight='bold')
    ax.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
    ax.grid(True, alpha=0.3, axis='x')

    # Add value labels
    for i, bar in enumerate(bars):
        width = bar.get_width()
        label_x = width + 1 if width > 0 else width - 1
        ax.text(label_x, bar.get_y() + bar.get_height()/2,
                f'{width:+.1f}%',
                ha='left' if width > 0 else 'right',
                va='center', fontsize=10, fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"[OK] Performance comparison chart saved: {output_file}")
    plt.close()

def create_data_sample(df, output_file='images/data_sample.png'):
    """Create a visual sample of the cleaned data"""
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.axis('tight')
    ax.axis('off')

    # Get a sample of data
    sample = df.head(10)[['trade_date', 'symbol', 'open_price', 'close_price', 'volume']].copy()
    sample['trade_date'] = sample['trade_date'].astype(str).str[:10]
    sample['open_price'] = sample['open_price'].apply(lambda x: f'${x:.2f}')
    sample['close_price'] = sample['close_price'].apply(lambda x: f'${x:.2f}')
    sample['volume'] = sample['volume'].apply(lambda x: f'{int(x):,}')

    sample.columns = ['Date', 'Ticker', 'Open', 'Close', 'Volume']

    table = ax.table(cellText=sample.values, colLabels=sample.columns,
                     cellLoc='left', loc='center',
                     colColours=['#4472C4']*5)

    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2)

    # Style header
    for i in range(5):
        table[(0, i)].set_facecolor('#4472C4')
        table[(0, i)].set_text_props(weight='bold', color='white')

    # Alternate row colors
    for i in range(1, 11):
        for j in range(5):
            if i % 2 == 0:
                table[(i, j)].set_facecolor('#F2F2F2')

    plt.title('Sample Extracted & Transformed Data', fontsize=16, fontweight='bold', pad=20)
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"[OK] Data sample saved: {output_file}")
    plt.close()

def main():
    """Generate all visualizations"""
    print("\n" + "="*60)
    print("GENERATING VISUALIZATIONS")
    print("="*60 + "\n")

    # Create images directory
    os.makedirs('images', exist_ok=True)

    # Load data
    print("Loading data...")
    df = load_data()
    print(f"[OK] Loaded {len(df)} records for {df['symbol'].nunique()} tickers\n")

    # Generate charts
    print("Creating visualizations...")
    create_price_trends(df)
    create_volume_analysis(df)
    create_performance_comparison(df)
    create_data_sample(df)

    print("\n" + "="*60)
    print("SUCCESS! All visualizations generated in images/ folder")
    print("="*60 + "\n")

if __name__ == '__main__':
    main()
