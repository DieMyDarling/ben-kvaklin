"""Replay the plan independently with rational numbers, without sending money."""
from fractions import Fraction


def number(text):
    return Fraction(text.strip().replace(",", "."))


def verify(bill, result):
    balances = {row["user_id"]: Fraction() for row in bill["members"]}
    total = sum(number(p["amount"]) for p in bill["purchases"])
    if total != number(result["total"]) or total != sum(number(m["share"]) for m in result["members"]):
        raise ValueError("Total or shares do not match purchases")
    for row in bill["purchases"]:
        balances[row["payer_id"]] += number(row["amount"])
    for row in result["members"]:
        balances[row["user_id"]] -= number(row["share"])
    for row in bill.get("payments", []):
        amount = number(row["base_amount"])
        balances[row["sender_id"]] += amount
        balances[row["receiver_id"]] -= amount
    for row in result["members"]:
        signed = number(row["balance"]) * (1 if row["creditor"] else -1)
        if balances[row["user_id"]] != signed:
            raise ValueError("Incorrect balance")
    for row in result["transfers"]:
        amount = number(row["amount"])
        if amount <= 0 or amount > min(-balances[row["from_user_id"]], balances[row["to_user_id"]]):
            raise ValueError("Invalid suggested transfer")
        balances[row["from_user_id"]] += amount
        balances[row["to_user_id"]] -= amount
    if any(balances.values()):
        raise ValueError("Unsettled balance")
