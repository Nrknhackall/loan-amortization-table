# Loan Amortization Table

Generate a CSV schedule for a fixed annual percentage rate with equal monthly payments. Each row separates payment, interest, principal, and remaining balance. Monetary amounts use cent rounding; the final payment is adjusted to clear the remaining balance.

```powershell
python loan_amortization_table.py 250000 6.5 360
```

The rate is nominal APR divided by 12 and the schedule is an estimate under that fixed-rate assumption; fees, variable rates, and lender-specific rounding are not modeled. Requires Python 3.10+ and the standard library only. Exit status is 0 on success and 2 for invalid inputs.

Run tests with `python -m unittest discover -s tests -v`.
