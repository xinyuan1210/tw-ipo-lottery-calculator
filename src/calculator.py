"""Core calculation engine for Taiwan stock IPO public subscription (公開申購).

Fee rules (standard TWSE/TPEx retail subscription):
- Handling fee (申購處理費): NT$20 per subscription (non-refundable)
- Winning notification mailing fee (中籤通知郵寄工本費): NT$50 (refunded if not drawn)
- Securities selling fee (賣出券商手續費): 0.1425% of proceeds (configurable discount, min NT$20)
- Securities transaction tax (證券交易稅): 0.3% for stocks, 0.1% for ETFs
"""

from dataclasses import dataclass, asdict
from typing import Literal, Dict, Any
import math


SecurityType = Literal["stock", "etf"]

DEFAULT_PROCESSING_FEE = 20
DEFAULT_MAILING_FEE = 50
DEFAULT_BROKER_FEE_RATE = 0.001425
DEFAULT_MIN_BROKER_FEE = 20
STOCK_TAX_RATE = 0.003
ETF_TAX_RATE = 0.001


@dataclass(frozen=True)
class SubscriptionInput:
    subscription_price: float          # 承銷價 (NT$ per share)
    market_price: float                # 參考市價 (NT$ per share)
    lots: int = 1                      # 申購張數 (each lot = 1,000 shares)
    shares_per_lot: int = 1000         # 每張股數 (usually 1,000)
    win_rate_pct: float = 1.0          # 預估中籤率 (%)
    lockup_days: int = 6               # 資金占用天數 (calendar or business days)
    security_type: SecurityType = "stock"
    broker_discount: float = 1.0       # 手續費折數 (e.g., 0.6 for 6折, 1.0 for no discount)
    min_broker_fee: int = DEFAULT_MIN_BROKER_FEE
    processing_fee: int = DEFAULT_PROCESSING_FEE
    mailing_fee: int = DEFAULT_MAILING_FEE

    def validate(self) -> None:
        if self.subscription_price <= 0:
            raise ValueError("subscription_price must be > 0")
        if self.market_price <= 0:
            raise ValueError("market_price must be > 0")
        if self.lots <= 0:
            raise ValueError("lots must be a positive integer")
        if self.shares_per_lot <= 0:
            raise ValueError("shares_per_lot must be > 0")
        if not (0.0 <= self.win_rate_pct <= 100.0):
            raise ValueError("win_rate_pct must be between 0 and 100")
        if self.lockup_days <= 0:
            raise ValueError("lockup_days must be > 0")
        if self.security_type not in ("stock", "etf"):
            raise ValueError("security_type must be 'stock' or 'etf'")
        if not (0.0 < self.broker_discount <= 1.0):
            raise ValueError("broker_discount must be in (0, 1]")


@dataclass(frozen=True)
class SubscriptionResult:
    total_shares: int
    gross_cost: int                    # 承銷價 × 股數
    capital_required: int              # 預扣總資金 = 價款 + 處理費 + 郵資
    gross_proceeds: int                # 市價 × 股數
    gross_spread: int                  # 價差（未扣稅費）
    spread_pct: float                  # 價差報酬率 (%)
    sell_broker_fee: int               # 賣出手續費
    transaction_tax: int               # 證券交易稅
    total_fees_if_win: int             # 中籤總成本（處理費+郵資+賣出手續費+證交稅）
    net_profit_if_win: int             # 中籤淨損益
    net_roi_if_win_pct: float          # 中籤淨報酬率 (%)
    loss_if_miss: int                  # 未中籤成本（處理費）
    expected_value: float              # 期望值 (NT$)
    expected_roi_pct: float            # 資金期望報酬率 (%)
    annualized_expected_roi_pct: float # 年化期望報酬率 (%)
    breakeven_win_rate_pct: float      # 損益兩平中籤率 (%)
    breakeven_sell_price: float        # 中籤損益兩平賣出價 (NT$)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _floor_ntd(amount: float) -> int:
    return int(math.floor(amount))


def calculate_subscription(params: SubscriptionInput) -> SubscriptionResult:
    """Compute spread, capital lockup, fees, net profit, and expected value."""
    params.validate()

    total_shares = params.lots * params.shares_per_lot
    gross_cost = round(params.subscription_price * total_shares)
    gross_proceeds = round(params.market_price * total_shares)
    capital_required = gross_cost + params.processing_fee + params.mailing_fee
    gross_spread = gross_proceeds - gross_cost
    spread_pct = (gross_spread / gross_cost) * 100.0

    raw_broker_fee = gross_proceeds * DEFAULT_BROKER_FEE_RATE * params.broker_discount
    sell_broker_fee = max(params.min_broker_fee, _floor_ntd(raw_broker_fee))

    tax_rate = STOCK_TAX_RATE if params.security_type == "stock" else ETF_TAX_RATE
    transaction_tax = _floor_ntd(gross_proceeds * tax_rate)

    total_fees_if_win = (
        params.processing_fee + params.mailing_fee + sell_broker_fee + transaction_tax
    )
    net_profit_if_win = gross_spread - total_fees_if_win
    net_roi_if_win_pct = (net_profit_if_win / capital_required) * 100.0

    loss_if_miss = params.processing_fee
    win_prob = params.win_rate_pct / 100.0
    expected_value = (win_prob * net_profit_if_win) - ((1.0 - win_prob) * loss_if_miss)
    expected_roi_pct = (expected_value / capital_required) * 100.0
    annualized_expected_roi_pct = expected_roi_pct * (365.0 / params.lockup_days)

    if net_profit_if_win > 0:
        breakeven_win_rate_pct = (loss_if_miss / (net_profit_if_win + loss_if_miss)) * 100.0
    else:
        breakeven_win_rate_pct = 100.0

    # Approximate break-even sell price: P * shares * (1 - fee_rate*discount - tax_rate) = gross_cost + fixed_fees
    effective_keep_rate = 1.0 - (DEFAULT_BROKER_FEE_RATE * params.broker_discount) - tax_rate
    fixed_fees = params.processing_fee + params.mailing_fee
    breakeven_sell_price = (gross_cost + fixed_fees) / (total_shares * effective_keep_rate)

    return SubscriptionResult(
        total_shares=total_shares,
        gross_cost=gross_cost,
        capital_required=capital_required,
        gross_proceeds=gross_proceeds,
        gross_spread=gross_spread,
        spread_pct=round(spread_pct, 2),
        sell_broker_fee=sell_broker_fee,
        transaction_tax=transaction_tax,
        total_fees_if_win=total_fees_if_win,
        net_profit_if_win=net_profit_if_win,
        net_roi_if_win_pct=round(net_roi_if_win_pct, 2),
        loss_if_miss=loss_if_miss,
        expected_value=round(expected_value, 2),
        expected_roi_pct=round(expected_roi_pct, 4),
        annualized_expected_roi_pct=round(annualized_expected_roi_pct, 2),
        breakeven_win_rate_pct=round(breakeven_win_rate_pct, 4),
        breakeven_sell_price=round(breakeven_sell_price, 2),
    )


def format_report_zh(params: SubscriptionInput, res: SubscriptionResult) -> str:
    """Return a readable Traditional Chinese summary report."""
    sec_label = "一般股票 (證交稅 0.3%)" if params.security_type == "stock" else "ETF (證交稅 0.1%)"
    lines = [
        "=== 台股公開申購試算結果 (Lite) ===",
        f"標的類型：{sec_label}",
        f"申購股數：{res.total_shares:,} 股（{params.lots} 張）",
        f"承銷價 / 參考市價：NT${params.subscription_price:,.2f} / NT${params.market_price:,.2f}",
        f"預估中籤率：{params.win_rate_pct:.2f}% | 資金占用：{params.lockup_days} 天",
        "",
        f"【資金占用】NT${res.capital_required:,}（價款 NT${res.gross_cost:,} + 處理費 NT${params.processing_fee} + 郵資 NT${params.mailing_fee}）",
        f"【未扣費價差】NT${res.gross_spread:,}（{res.spread_pct:+.2f}%）",
        f"【中籤稅費】NT${res.total_fees_if_win:,}（手續費 NT${res.sell_broker_fee:,} + 證交稅 NT${res.transaction_tax:,} + 固定費 NT${params.processing_fee + params.mailing_fee}）",
        f"【中籤淨損益】NT${res.net_profit_if_win:,}（報酬率 {res.net_roi_if_win_pct:+.2f}%）",
        f"【未中籤成本】NT${res.loss_if_miss:,}",
        "",
        f"【期望值 EV】NT${res.expected_value:,.2f}（資金期望報酬 {res.expected_roi_pct:+.4f}%）",
        f"【年化期望報酬】{res.annualized_expected_roi_pct:+.2f}%",
        f"【損益兩平中籤率】{res.breakeven_win_rate_pct:.4f}%",
        f"【中籤損益兩平價】NT${res.breakeven_sell_price:,.2f}",
    ]
    return "\n".join(lines)
