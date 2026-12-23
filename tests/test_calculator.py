import unittest
from src.calculator import SubscriptionInput, calculate_subscription


class TestIPOCalculator(unittest.TestCase):
    def test_standard_stock_profit(self):
        params = SubscriptionInput(
            subscription_price=50.0,
            market_price=68.0,
            lots=1,
            win_rate_pct=1.0,
            lockup_days=6,
            security_type="stock",
            broker_discount=1.0,
        )
        res = calculate_subscription(params)
        self.assertEqual(res.total_shares, 1000)
        self.assertEqual(res.gross_cost, 50000)
        self.assertEqual(res.capital_required, 50070)
        self.assertEqual(res.gross_spread, 18000)
        self.assertEqual(res.sell_broker_fee, 96)   # floor(68000 * 0.001425)
        self.assertEqual(res.transaction_tax, 204)  # floor(68000 * 0.003)
        self.assertEqual(res.total_fees_if_win, 370)
        self.assertEqual(res.net_profit_if_win, 17630)
        self.assertAlmostEqual(res.expected_value, 156.5, places=2)

    def test_etf_tax_rate_and_min_fee(self):
        params = SubscriptionInput(
            subscription_price=10.0,
            market_price=10.5,
            lots=1,
            win_rate_pct=5.0,
            lockup_days=5,
            security_type="etf",
            broker_discount=0.6,
        )
        res = calculate_subscription(params)
        self.assertEqual(res.sell_broker_fee, 20)  # min broker fee applies
        self.assertEqual(res.transaction_tax, 10)  # floor(10500 * 0.001)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            calculate_subscription(SubscriptionInput(subscription_price=-10, market_price=20))
        with self.assertRaises(ValueError):
            calculate_subscription(SubscriptionInput(subscription_price=10, market_price=20, win_rate_pct=150))


if __name__ == "__main__":
    unittest.main()
