"""Streamlit web UI for the Taiwan Stock IPO Lottery Calculator (Lite)."""

import streamlit as st
from src.calculator import SubscriptionInput, calculate_subscription

st.set_page_config(
    page_title="台股公開申購試算 (Lite)",
    page_icon="📈",
    layout="centered",
)

st.title("📈 台股公開申購試算 (Lite)")
st.caption("輸入承銷價、市價與申購條件，快速估算價差、預扣資金占用與期望值。")

with st.form("ipo_form"):
    col1, col2 = st.columns(2)
    with col1:
        sub_price = st.number_input("承銷價 (NT$)", min_value=1.0, value=50.0, step=0.5)
        lots = st.number_input("申購張數", min_value=1, value=1, step=1)
        win_rate = st.number_input("預估中籤率 (%)", min_value=0.0, max_value=100.0, value=1.2, step=0.1)
    with col2:
        mkt_price = st.number_input("參考市價 (NT$)", min_value=1.0, value=68.0, step=0.5)
        lockup_days = st.number_input("資金占用天數", min_value=1, value=6, step=1)
        broker_discount = st.number_input("賣出手續費折數", min_value=0.1, max_value=1.0, value=0.6, step=0.05)

    sec_type = st.radio(
        "標的類型",
        options=["stock", "etf"],
        format_func=lambda x: "一般股票（證交稅 0.3%）" if x == "stock" else "ETF（證交稅 0.1%）",
        horizontal=True,
    )
    submitted = st.form_submit_button("開始試算", type="primary", use_container_width=True)

if submitted:
    params = SubscriptionInput(
        subscription_price=sub_price,
        market_price=mkt_price,
        lots=int(lots),
        win_rate_pct=win_rate,
        lockup_days=int(lockup_days),
        security_type=sec_type,
        broker_discount=broker_discount,
    )
    res = calculate_subscription(params)

    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("預扣總資金", f"NT${res.capital_required:,}")
    m2.metric("中籤淨損益", f"NT${res.net_profit_if_win:,}", f"{res.net_roi_if_win_pct:+.2f}%")
    m3.metric("期望值 (EV)", f"NT${res.expected_value:,.2f}", f"年化 {res.annualized_expected_roi_pct:+.1f}%")

    st.subheader("明細")
    st.table({
        "項目": [
            "未扣費價差",
            "賣出手續費",
            "證券交易稅",
            "固定費用（處理費 NT$20 + 郵資 NT$50）",
            "未中籤成本（處理費）",
            "損益兩平中籤率",
            "中籤損益兩平價",
        ],
        "數值": [
            f"NT${res.gross_spread:,} ({res.spread_pct:+.2f}%)",
            f"NT${res.sell_broker_fee:,}",
            f"NT${res.transaction_tax:,}",
            f"NT${params.processing_fee + params.mailing_fee}",
            f"NT${res.loss_if_miss}",
            f"{res.breakeven_win_rate_pct:.4f}%",
            f"NT${res.breakeven_sell_price:,.2f}",
        ],
    })

    if res.expected_value > 0:
        st.success("在此假設下，期望值為正；仍請留意新股上市後波動與流動性風險。")
    else:
        st.warning("在此假設下，期望值為負，建議再確認市價折價空間或中籤率假設。")

st.divider()
st.markdown(
    "需要完整的 **Excel 多檔追蹤與歷史紀錄版**？歡迎前往我的 Gumroad 賣場查看：`[Add Gumroad URL here]`。"
)
