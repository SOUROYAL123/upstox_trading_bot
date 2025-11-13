# Create a virtual environment (optional but recommended)
python -m venv stock_scanner_env
source stock_scanner_env/bin/activate  # On Windows: stock_scanner_env\Scripts\activate

# Install required packages
pip install pandas numpy yfinance matplotlib

# Create a simple example tickers file if you don't have one
echo "Ticker" > sp500_tickers.csv
echo "AAPL" >> sp500_tickers.csv
echo "MSFT" >> sp500_tickers.csv
echo "GOOGL" >> sp500_tickers.csv
# Add more tickers or replace with your actual list of 500 stocks