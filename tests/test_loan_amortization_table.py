import unittest
from decimal import Decimal

from loan_amortization_table import render_csv, schedule


class AmortizationTests(unittest.TestCase):
    def test_zero_interest(self):
        rows = schedule("120", "0", 3)
        self.assertEqual([row.payment for row in rows], [Decimal("40.00")] * 3)
        self.assertEqual(rows[-1].balance, Decimal("0.00"))

    def test_positive_rate_and_final_payoff(self):
        rows = schedule("1000", "12", 12)
        self.assertEqual(len(rows), 12)
        self.assertTrue(all(row.balance >= 0 for row in rows))
        self.assertEqual(rows[-1].balance, Decimal("0.00"))
        self.assertEqual(sum(row.principal for row in rows), Decimal("1000.00"))

    def test_interest_declines_for_fixed_payment(self):
        rows = schedule("500", "6", 6)
        self.assertGreater(rows[0].interest, rows[-1].interest)

    def test_negative_rate_rejected(self):
        with self.assertRaisesRegex(ValueError, "rate non-negative"):
            schedule("10000", "-1", 12)

    def test_invalid_arguments(self):
        with self.assertRaises(ValueError):
            schedule("0", "5", 10)
        with self.assertRaises(ValueError):
            schedule("100", "5", 0)

    def test_csv_header_and_values(self):
        output = render_csv(schedule("10", "0", 1))
        self.assertIn("period,payment,interest,principal,balance", output)
        self.assertIn("1,10.00,0.00,10.00,0.00", output)


if __name__ == "__main__":
    unittest.main()
