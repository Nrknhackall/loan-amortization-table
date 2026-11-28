"""Build a fixed-rate, level-payment amortization schedule."""
from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from io import StringIO

CENT = Decimal("0.01")


def cents(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Installment:
    period: int
    payment: Decimal
    interest: Decimal
    principal: Decimal
    balance: Decimal


def schedule(principal: str, annual_rate_percent: str, periods: int) -> list[Installment]:
    try:
        amount = Decimal(principal)
        annual_rate = Decimal(annual_rate_percent)
    except InvalidOperation as exc:
        raise ValueError("principal and annual rate must be decimal numbers") from exc
    if not amount.is_finite() or not annual_rate.is_finite():
        raise ValueError("principal and rate must be finite")
    if amount <= 0 or annual_rate < 0 or periods < 1:
        raise ValueError("principal must be positive; rate non-negative; periods at least 1")
    amount = cents(amount)
    rate = annual_rate / Decimal(1200)
    if rate == 0:
        regular_payment = cents(amount / periods)
    else:
        regular_payment = cents(amount * rate / (Decimal(1) - (Decimal(1) + rate) ** (-periods)))
    first_interest = cents(amount * rate)
    if periods > 1 and regular_payment <= first_interest:
        raise ValueError("payment does not exceed first-period interest")
    rows = []
    balance = amount
    for period in range(1, periods + 1):
        interest = cents(balance * rate)
        payment = regular_payment
        if period == periods or payment >= balance + interest:
            payment = balance + interest
        principal_paid = payment - interest
        if principal_paid <= 0:
            raise ValueError("payment does not reduce principal")
        balance = cents(max(Decimal(0), balance - principal_paid))
        rows.append(Installment(period, payment, interest, principal_paid, balance))
    return rows


def render_csv(rows: list[Installment]) -> str:
    buffer = StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=("period", "payment", "interest", "principal", "balance"), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: f"{value:.2f}" if isinstance(value, Decimal) else value for key, value in asdict(row).items()})
    return buffer.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Calculate a fixed-rate monthly repayment schedule")
    parser.add_argument("principal")
    parser.add_argument("annual_rate_percent")
    parser.add_argument("periods", type=int, help="number of monthly payments")
    args = parser.parse_args(argv)
    try:
        rows = schedule(args.principal, args.annual_rate_percent, args.periods)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(render_csv(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
