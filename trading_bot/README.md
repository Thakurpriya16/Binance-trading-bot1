# Trading Bot – Binance Futures Testnet

A clean, structured Python CLI application for placing orders on the **Binance Futures Testnet (USDT-M)**.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py         # Binance REST API wrapper
│   ├── orders.py         # Order placement logic
│   ├── validators.py     # Input validation
│   └── logging_config.py # Logging setup
├── cli.py                # CLI entry point
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Register a Binance Futures Testnet account

Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com) and register.

### 2. Generate API credentials

In the testnet dashboard → **API Key** → generate a key pair.

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Export your credentials

```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
```

Or on Windows (PowerShell):

```powershell
$env:BINANCE_API_KEY = "your_api_key_here"
$env:BINANCE_API_SECRET = "your_api_secret_here"
```

---

## Usage

### Test connectivity

```bash
python cli.py ping
```

### Check account balance

```bash
python cli.py account
```

### Place a MARKET order

```bash
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a LIMIT order

```bash
python cli.py place --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000
```

### Place a STOP_MARKET order *(bonus)*

```bash
python cli.py place --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 95000
```

---

## Supported Order Types

| Type          | Required fields              |
|---------------|------------------------------|
| `MARKET`      | symbol, side, quantity       |
| `LIMIT`       | symbol, side, quantity, price |
| `STOP_MARKET` | symbol, side, quantity, stop-price |

---

## Logging

Logs are written to `logs/trading_YYYYMMDD.log`.

- **Console**: INFO level and above
- **File**: DEBUG level and above (includes full request/response details)

---

## Assumptions

- Only **USDT-M** perpetual futures are targeted (testnet).
- Credentials are supplied via environment variables (not hardcoded).
- `STOP_MARKET` is used as the bonus "Stop-Limit" variant available on Binance Futures.
- `timeInForce` defaults to `GTC` for LIMIT orders.
- No position-side switching (default one-way mode assumed).

---

## Error Handling

- **Validation errors**: caught before any API call; descriptive messages printed.
- **API errors**: `BinanceAPIError` raised with Binance error code + message.
- **Network errors**: `ConnectionError` / `TimeoutError` with clear messages.
- All errors are logged to file with full context.
