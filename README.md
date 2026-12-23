# tw-ipo-lottery-calculator 📈

A free, lightweight **Python & Streamlit** calculator for **Taiwan stock IPO public subscriptions (台股公開申購)** — computing price spread, required capital lockup, transaction fees/taxes, expected value (EV), and break-even win rate.

> This is the **open Lite version** inspired by my commercial Excel tool. The paid Excel workbook (multi-IPO tracker & historical logs) is **not** included in this repository — see the Gumroad link below.

---

## 1. What It Is

Retail investors applying for Taiwan IPOs (抽籤) need to pre-fund the full subscription amount plus fixed fees before knowing whether they will be drawn. This tool quantifies:

- **Capital required (預扣總資金):** Subscription cost + NT\$20 processing fee + NT\$50 winning mailing fee
- **Net profit if drawn (中籤淨損益):** Spread minus processing, mailing, brokerage selling fee (`0.1425%`, configurable discount, min NT\$20), and securities transaction tax (`0.3%` stock / `0.1%` ETF)
- **Expected value (期望值 EV) & annualized EV:** Accounts for win probability, lockup days, and the NT\$20 loss on misses
- **Break-even win rate & sell price**

## 2. What I Built

- **Domain calculation engine (`src/calculator.py`):** Clean dataclass-based Python module with input validation and Taiwan market fee rules.
- **Interactive web UI (`app.py`):** Streamlit form interface with instant metrics and breakdown table.
- **CLI runner (`cli.py`):** Quick terminal usage for batch checks or scripting.
- **Automated unit tests (`tests/test_calculator.py`):** Covers stock vs. ETF tax rates, minimum brokerage fee logic, expected value math, and invalid-input checks.

## 3. Tech Stack

- **Python 3.10+** (standard library for core engine & CLI)
- **Streamlit** (web interface)
- **unittest** (automated tests)

## 4. How to Run / Online Demo

### CLI (zero external dependencies)

```bash
python cli.py --sub 50 --mkt 68 --lots 1 --win-rate 1.2 --days 6 --discount 0.6
```

### Streamlit Web App

```bash
pip install -r requirements.txt
streamlit run app.py
```

### Run Tests

```bash
python -m unittest discover -s tests -v
```

### Full Excel Version & Screenshots

- **Full Excel Tool (Gumroad):** *\[Add Gumroad product URL\]*
- **Screenshots:** Place UI screenshots under `assets/` (e.g., `assets/app-preview.png`) and link them here.

*Disclaimer: For educational and analytical use only. Does not constitute investment advice.*
