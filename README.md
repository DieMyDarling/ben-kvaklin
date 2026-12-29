# Ben Kvaklin

![Python](https://img.shields.io/badge/Python-3.11%2B-345584) ![Dependencies](https://img.shields.io/badge/dependencies-standard_library-27644a) ![Offline](https://img.shields.io/badge/offline-yes-314760)

**Who still owes whom after a group trip?** Ben separates purchases from repayments, splits shared costs, and checks the proposed transfers by replaying them. This is the standalone settlement engine from [Ben Kvaklin](https://t.me/ben_kvaklin_bot), not a Telegram server. It runs locally, without credentials or network access.

[Try the example](examples/weekend.json) · [Verified output](docs/weekend.json) · [Decisions and limits](docs/decisions.md) · [По-русски](docs/README.ru.md)

## One weekend, three friends

Ada paid $90 for groceries. Bo paid $30 for a taxi. Ada also covered a $12 ticket **only for Cy**. Cy already sent Ada $20. What is left?

```mermaid
flowchart LR
    A["Groceries $90 + taxi $30"] --> B["$40 each"]
    B --> C["Bo owes $40 less $30 paid"]
    B --> D["Cy owes $40 + $12 ticket"]
    D --> E["Cy already sent $20"]
    C -->|"$10"| F["Ada receives $42"]
    E -->|"$32"| F
```

| Person | Bought | Own share | Already transferred | Remaining |
| --- | ---: | ---: | ---: | --- |
| Ada | $102 | $40 | Received $20 | Receives $42 |
| Bo | $30 | $40 | $0 | Sends $10 |
| Cy | $0 | $52 | Sent $20 | Sends $32 |

The receipt stays **$132**, not $152. A repayment reduces debt, never creates another expense.

## Run it

From the repository root, using Python 3.11 or newer:

```sh
python -m ben examples/weekend.json
python -m ben examples/rounding.json
python -m ben examples/overpaid.json
python -m unittest -v
```

The CLI reads one UTF-8 JSON file and prints JSON. It never sends money. Use anonymous string IDs and decimal **strings** in one currency. Each purchase is shared by everyone unless it names one other beneficiary. Payments use `base_amount` already converted into the bill currency. The engine does not fetch exchange rates.

## What I wanted to catch

- **An indivisible bill.** [100,000 IDR split three ways](examples/rounding.json) becomes 33,334 + 33,333 + 33,333. Membership order determines the extra unit.
- **A reversed debt.** In [this example](examples/overpaid.json), Sam sent €15 against a €12.25 share. Jo must send €2.75 back.
- **A plausible but wrong plan.** [The verifier](ben/verify.py) recomputes balances using rational numbers and rejects even a one-cent shortfall. [Tests](test_ben.py) also apply every proposed transfer to 1,000 deterministic synthetic bills and settle each one again.

The [core](ben/split_math.py) comes from Ben Kvaklin 1.10.0. The offline CLI and independent checks are specific to this project. No bot sessions, database exports, payment integrations or deployment scripts are included.
