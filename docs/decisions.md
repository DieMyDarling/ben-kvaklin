# Settlement decisions

**Two ledgers.** A purchase adds to the payer's credit and the group's spending. A repayment only changes two balances. The balance is purchases paid minus allocated share plus money sent minus money received. Positive means the member should receive money. JSON stores the magnitude and a separate creditor flag.

**No floating point.** Money enters as decimal strings with up to eight fractional digits. The core scales by 100,000,000. Equal shares use the currency precision in [split_math.py](../ben/split_math.py) or the finest shared input, whichever is finer. These are product conventions, not a complete ISO currency table. A targeted purchase keeps its exact amount. Shared remainder units go to earlier members; callers must preserve member order.

**Stable matching.** Walk debtors and creditors in input order. Every step clears at least one balance, so n members need at most n−1 suggested transfers. This does not minimize transfer count globally. Settlement takes linear time in members, purchases and payments, with linear working space in members.

**Verification boundary.** The verifier trusts the allocation policy but checks conservation, signed balances and settlement independently with fractions. Explicit examples test the allocation policy itself. Input rows are events, not idempotency keys: duplicates count twice. Include each real transaction once.

**Provenance.** The settlement module matches Ben Kvaklin 1.10.0 byte for byte (SHA-256 `0b42c8d8c33e740203109b0a8be749e6b341b646683dbaefeb942390ea20a914`). Only the decimal helpers and currency list are needed from its money module. The examples are synthetic.
