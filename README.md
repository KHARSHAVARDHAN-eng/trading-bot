# Binance Futures Testnet Trading Bot

**Overview**  
A production-style Python application designed as a structured CLI tool. It enables users to programmatically place futures trades on the Binance Testnet, incorporating strict error handling, pre-trade safety checks, and simulation capabilities.  
Designed with a focus on reliability, safety, and modular architecture.

---

### Features

**1. Trade Execution on Binance Futures**
* **MARKET Orders:** Executes a trade immediately at the current market price.
* **LIMIT Orders:** Places an order at a specific target price, enforcing Binance’s required Good ‘Til Canceled (GTC) parameter.
* **STOP Orders:** Triggers a LIMIT order when the specified stop price is reached.

**2. Auto-Configuration & Environment Handling**
* Validates system configurations before initializing network clients.
* Automatically detects missing environment variables or placeholder API keys. 
* Generates a `.env` template if none exists and exits gracefully with setup instructions, preventing failed API requests.

**3. Pre-Trade Financial Diagnostics**
* Preemptively fetches the available USDT margin balance before placing an order.
* Estimates required margin using quantity and price (assuming default leverage).
* Halts execution and notifies the user if the required margin exceeds the available balance, serving as a proactive safeguard against API rejection.

**4. Dry-Run Simulation**
* Supports a `--dry-run` flag for isolated configuration testing.
* Validates input payloads and emits a simulated internal success response without committing a live network request or risking testnet margin.

**5. Network Resiliency**
* Distinctly separates client-side validation errors from network instability.
* Handles transient failures using an exponential backoff retry mechanism to improve reliability during exchange outages (HTTP 5xx errors).

**6. Professional CLI Interface & Diagnostics Logging**
* Outputs cleanly formatted and color-coded terminal blocks to map parameters, margin diagnostics, and output status codes.
* Logs timestamped API requests, responses, and errors to `logs/app.log` using a RotatingFileHandler (5MB limit).

---

## Installation & Setup

1. **Establish a Python 3.9+ Virtual Environment and Install the locked requirements:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. **Configure your Credentials:**
Run the bot without arguments to automatically generate a template `.env` file, then add your Testnet keys:
```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

---

## Running the Bot

The bot handles exponential retries and formatting cleanly. Ensure you use the `--quantity` correctly for your expected trading pairs.

### Example 1: Execute a MARKET BUY Order
```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.05
```

### Example 2: Execute a LIMIT SELL Order
*LIMIT orders enforce `--price` flags natively, and inject `timeInForce="GTC"`*
```bash
python main.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.1 --price 68500
```

### Example 3: Execute a STOP-LIMIT (Trigger) Order
*STOP orders require both `--price` (execution limit rate) and `--stop-price` (trigger rate).*
```bash
python main.py --symbol BTCUSDT --side SELL --type STOP --quantity 0.05 --price 64000 --stop-price 64500
```

### Example 4: Execute a Dry-Run Validations Check
*Simulates the payload request and prevents exchange execution. Validates margin logic accurately.*
```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.05 --dry-run
```
