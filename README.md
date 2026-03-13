# Binance Futures Testnet – Trading Bot

A clean, modular Python CLI application that places **Market**, **Limit**, and **Stop-Market** orders on the Binance Futures Testnet (USDT-M).

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package marker
│   ├── client.py            # Binance REST client (auth, signing, HTTP)
│   ├── orders.py            # Order placement logic + OrderResult dataclass
│   ├── validators.py        # CLI input validation helpers
│   ├── logging_config.py    # File + console logging setup
│   └── cli.py               # argparse CLI entry point
├── logs/
│   ├── market_order_sample.log
│   └── limit_order_sample.log
├── README.md
└── requirements.txt
```

---

## Setup

### 1 – Prerequisites

- Python 3.9 or higher
- `pip` package manager

### 2 – Install dependencies

```bash
pip install -r requirements.txt
```

### 3 – Binance Testnet credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com) and create a free account.
2. Generate an API key + secret from the **API** section.
3. Export them as environment variables (recommended):

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

Or pass them directly via `--api-key` / `--api-secret` flags on every command.

---

## How to Run

Run the bot from the **`trading_bot/`** root directory:

```bash
cd trading_bot
```

### Place a Market BUY order

```bash
python -m bot.cli \
  --symbol BTCUSDT \
  --side   BUY \
  --type   MARKET \
  --quantity 0.001
```

### Place a Market SELL order

```bash
python -m bot.cli \
  --symbol BTCUSDT \
  --side   SELL \
  --type   MARKET \
  --quantity 0.001
```

### Place a Limit BUY order

```bash
python -m bot.cli \
  --symbol   BTCUSDT \
  --side     BUY \
  --type     LIMIT \
  --quantity 0.001 \
  --price    58000
```

### Place a Limit SELL order (IOC)

```bash
python -m bot.cli \
  --symbol   ETHUSDT \
  --side     SELL \
  --type     LIMIT \
  --quantity 0.01 \
  --price    3200 \
  --tif      IOC
```

### Place a Stop-Market order (bonus order type)

```bash
python -m bot.cli \
  --symbol     BTCUSDT \
  --side       BUY \
  --type       STOP_MARKET \
  --quantity   0.001 \
  --stop-price 60000
```

### Enable verbose (DEBUG) console output

```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --verbose
```

---

## CLI Reference

| Flag | Required | Description |
|------|----------|-------------|
| `--symbol` | ✅ | Trading pair (e.g. `BTCUSDT`, `ETHUSDT`) |
| `--side` | ✅ | `BUY` or `SELL` |
| `--type` | ✅ | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` | ✅ | Order size (e.g. `0.001`) |
| `--price` | LIMIT only | Limit price |
| `--stop-price` | STOP_MARKET only | Trigger price |
| `--tif` | LIMIT optional | `GTC` (default) / `IOC` / `FOK` |
| `--api-key` | if env not set | Testnet API key |
| `--api-secret` | if env not set | Testnet API secret |
| `--log-dir` | ❌ | Log output directory (default: `logs/`) |
| `--verbose` | ❌ | Show DEBUG output in console |

---

## Sample Output

```
📋  Order Request Summary
   Symbol   : BTCUSDT
   Side     : BUY
   Type     : MARKET
   Quantity : 0.001

         ✅  ORDER PLACED SUCCESSFULLY        
────────────────────────────────────────────────────
  Order ID      : 3865823741
  Symbol        : BTCUSDT
  Side          : BUY
  Type          : MARKET
  Status        : FILLED
  Executed Qty  : 0.001
  Avg Price     : 57823.10
────────────────────────────────────────────────────
```

---

## Logging

- Logs are written to `logs/trading_bot_YYYYMMDD.log`
- Every API request and response body is logged at **DEBUG** level
- Order placement events are logged at **INFO** level
- Errors and exceptions are logged at **ERROR** level
- Console output is **INFO** and above by default (`--verbose` enables DEBUG)

Sample log files are included in the `logs/` directory.

---

## Assumptions

1. **Testnet only** – The base URL is hard-coded to `https://testnet.binancefuture.com`. Do not use real API credentials.
2. **USDT-M perpetual futures** – All orders target the `/fapi/v1/order` endpoint (USDT-margined contracts).
3. **Quantity precision** – The caller is responsible for supplying a quantity that matches the symbol's `stepSize` filter (Testnet is lenient).
4. **No dependency on `python-binance`** – Raw `requests` calls are used to keep the dependency footprint minimal and demonstrate understanding of the API.
5. **Credentials via env vars** – The recommended approach is `BINANCE_API_KEY` / `BINANCE_API_SECRET` environment variables.

---

## Error Handling

| Scenario | Behaviour |
|----------|-----------|
| Missing/empty API credentials | Exits with a clear message before any network call |
| Invalid CLI inputs (bad symbol, wrong price for order type, etc.) | Validation error printed + exits with code 1 |
| Binance API error (e.g. -1121 Invalid symbol) | Error code + message printed + logged |
| Network timeout / connection failure | Exception caught, logged, user-friendly message shown |
