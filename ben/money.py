"""Exact monetary rules ported from the live Cashier receipt node.

Amounts crossing the boundary are decimal strings. All arithmetic uses integer
units of 10**-8; neither binary floats nor ambient Decimal precision are used.
"""
import re

CURRENCIES = tuple("USD EUR JPY GBP CHF CNY AUD CAD HKD SGD INR KRW NZD SEK NOK DKK MXN BRL ZAR RUB TRY PLN TWD THB IDR MYR PHP VND AED SAR ILS CZK HUF RON CLP COP PEN ARS EGP PKR BDT KZT UAH GEL AMD QAR KWD BHD OMR MAD BYN MNT".split())
UNIT = 100_000_000
MAX_UNITS = 10**26


def decimal(value: str) -> int:
    if not isinstance(value, str):
        raise ValueError("Amount must be a decimal string")
    text = value.strip().replace(",", ".", 1)
    if not re.fullmatch(r"[0-9]{1,19}(?:\.[0-9]{1,8})?", text):
        raise ValueError("Invalid amount")
    whole, _, fraction = text.partition(".")
    units = int(whole) * UNIT + int(fraction.ljust(8, "0"))
    if units > MAX_UNITS:
        raise ValueError("Amount too large")
    return units


def decimal_string(units: int) -> str:
    whole, remainder = divmod(units, UNIT)
    fraction = str(remainder).zfill(8).rstrip("0")
    return str(whole) + ("." + fraction if fraction else "")
