"""Command-line interface for the Taiwan Stock IPO Lottery Calculator."""

import argparse
from src.calculator import SubscriptionInput, calculate_subscription, format_report_zh


def main() -> None:
    parser = argparse.ArgumentParser(
        description="台股公開申購試算 CLI (Lite)"
    )
    parser.add_argument("--sub", type=float, required=True, help="承銷價 (NT$)")
    parser.add_argument("--mkt", type=float, required=True, help="參考市價 (NT$)")
    parser.add_argument("--lots", type=int, default=1, help="申購張數 (預設 1)")
    parser.add_argument("--win-rate", type=float, default=1.0, help="預估中籤率 % (預設 1.0)")
    parser.add_argument("--days", type=int, default=6, help="資金占用天數 (預設 6)")
    parser.add_argument("--type", dest="security_type", choices=["stock", "etf"], default="stock")
    parser.add_argument("--discount", type=float, default=1.0, help="賣出手續費折數 (預設 1.0)")
    args = parser.parse_args()

    params = SubscriptionInput(
        subscription_price=args.sub,
        market_price=args.mkt,
        lots=args.lots,
        win_rate_pct=args.win_rate,
        lockup_days=args.days,
        security_type=args.security_type,
        broker_discount=args.discount,
    )
    result = calculate_subscription(params)
    print(format_report_zh(params, result))


if __name__ == "__main__":
    main()
