import requests
import pandas as pd
from config import ALPHA_VANTAGE_API_KEY, STOCKS, CRYPTOS  
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def fetch_stock_price(ticker):
    """Fetch live stock price for a single ticker from Alpha Vantage."""
    
    url = "https://www.alphavantage.co/query"
    
    params = {
        "function": "GLOBAL_QUOTE",
        "symbol":   ticker,
        "apikey":   ALPHA_VANTAGE_API_KEY
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        quote = data.get("Global Quote", {})

        if not quote:
            print(f"    No data found for {ticker}. Check the ticker symbol.")
            return None

        return {
            "Name":          ticker,
            "Symbol":        ticker,
            "Price (USD)":   float(quote["05. price"]),
            "Open (USD)":    float(quote["02. open"]),
            "High (USD)":    float(quote["03. high"]),
            "Low (USD)":     float(quote["04. low"]),
            "Change (%)":    float(quote["10. change percent"].replace("%", "")),
            "Volume":        int(quote["06. volume"]),
            "Type":          "Stock"
        }

    except requests.exceptions.Timeout:
        print(f"   Timeout error for {ticker}. Try again.")
        return None

    except requests.exceptions.ConnectionError:
        print(f"   No internet connection.")
        return None

    except Exception as e:
        print(f"   Error fetching {ticker}: {e}")
        return None


def get_all_stocks():
    """Fetch prices for all stocks in config and return a DataFrame."""
    
    print("\n Fetching Stock Prices...")
    print("-" * 40)

    results = []

    for ticker in STOCKS:
        print(f"   Fetching {ticker}...")
        stock_data = fetch_stock_price(ticker)
        
        if stock_data:
            results.append(stock_data)
            print(f"  ✅ {ticker} — ${stock_data['Price (USD)']:.2f}  ({stock_data['Change (%)']:+.2f}%)")

    if not results:
        print("   No stock data retrieved.")
        return pd.DataFrame()

    return pd.DataFrame(results)




def fetch_all_crypto():
    """Fetch live prices for all cryptos from CoinGecko API."""

    print("\n Fetching Crypto Prices...")
    print("-" * 40)

    url = "https://api.coingecko.com/api/v3/coins/markets"

    params = {
        "vs_currency":   "usd",
        "ids":           ",".join(CRYPTOS),   
        "order":         "market_cap_desc",
        "sparkline":     "false",
        "price_change_percentage": "24h"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        if not data:
            print("   No crypto data returned.")
            return pd.DataFrame()

        results = []

        for coin in data:
            change = coin.get("price_change_percentage_24h") or 0.0
            volume = coin.get("total_volume") or 0

            results.append({
                "Name":        coin["name"],
                "Symbol":      coin["symbol"].upper(),
                "Price (USD)": float(coin["current_price"]),
                "Open (USD)":  float(coin["current_price"]) - float(coin.get("price_change_24h") or 0),
                "High (USD)":  float(coin.get("high_24h") or 0),
                "Low (USD)":   float(coin.get("low_24h") or 0),
                "Change (%)":  float(change),
                "Volume":      int(volume),
                "Type":        "Crypto"
            })

            print(f"   {coin['name']} ({coin['symbol'].upper()}) — ${coin['current_price']:,.2f}  ({change:+.2f}%)")

        return pd.DataFrame(results)

    except requests.exceptions.Timeout:
        print("   Timeout error fetching crypto. Try again.")
        return pd.DataFrame()

    except requests.exceptions.ConnectionError:
        print("   No internet connection.")
        return pd.DataFrame()

    except Exception as e:
        print(f"   Error fetching crypto data: {e}")
        return pd.DataFrame()


if __name__ == "__main__":
    print("=" * 40)
    print("    Personal Finance Dashboard")
    print("=" * 40)

    # Fetch stocks
    stock_df = get_all_stocks()

    # Fetch crypto
    crypto_df = fetch_all_crypto()

    combined_df = pd.concat([stock_df, crypto_df], ignore_index=True)

    print("\n Full  Summary:")
    print("=" * 60)
    print(combined_df[["Type", "Name", "Symbol", "Price (USD)", "Change (%)"]].to_string(index=False))
    print("=" * 60)
    print(f"\n Total Assets Tracked: {len(combined_df)}")