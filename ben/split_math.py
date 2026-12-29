"""Exact equal shares and deterministic net transfers; no binary money floats."""
from .money import decimal, decimal_string

ZERO_DECIMAL = frozenset('JPY KRW VND IDR CLP'.split())
THREE_DECIMAL = frozenset(('KWD','BHD','OMR'))


def settle(members, purchases, currency, payments=()):
    ids = [member['user_id'] for member in members]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError('Unique participants required')
    paid = dict.fromkeys(ids, 0)
    individual = dict.fromkeys(ids, 0)
    places = 0 if currency in ZERO_DECIMAL else 3 if currency in THREE_DECIMAL else 2
    for purchase in purchases:
        if purchase['payer_id'] not in paid:
            raise ValueError('Unknown payer')
        amount = decimal(purchase['amount'])
        if amount <= 0: raise ValueError('Positive purchase required')
        paid[purchase['payer_id']] += amount
        target = purchase.get('beneficiary_id')
        if target is None:
            places = max(places, len(decimal_string(amount).partition('.')[2]))
        elif target not in paid or target == purchase['payer_id']:
            raise ValueError('Invalid beneficiary')
        else:
            individual[target] += amount
    quantum = 10 ** (8 - places)
    total = sum(paid.values())
    common = total - sum(individual.values())
    units, remainder = divmod(common // quantum, len(ids))
    shares = {uid: individual[uid] + (units + (index < remainder)) * quantum for index,uid in enumerate(ids)}
    balances = {uid: paid[uid] - shares[uid] for uid in ids}
    for payment in payments:
        sender, receiver = payment['sender_id'], payment['receiver_id']
        amount = decimal(payment['base_amount'])
        if sender not in balances or receiver not in balances or sender == receiver or amount <= 0:
            raise ValueError('Invalid transfer')
        balances[sender] += amount
        balances[receiver] -= amount
    debtors = [[uid,-balance] for uid,balance in balances.items() if balance < 0]
    creditors = [[uid,balance] for uid,balance in balances.items() if balance > 0]
    transfers=[]
    i=j=0
    while i < len(debtors) and j < len(creditors):
        amount=min(debtors[i][1],creditors[j][1])
        transfers.append({'from_user_id':debtors[i][0],'to_user_id':creditors[j][0],'amount':decimal_string(amount)})
        debtors[i][1]-=amount;creditors[j][1]-=amount
        if not debtors[i][1]:i+=1
        if not creditors[j][1]:j+=1
    assert sum(shares.values())==total and sum(balances.values())==0
    return {'currency':currency,'total':decimal_string(total),'rounding_places':places,
        'common':decimal_string(common),'individual':decimal_string(total-common),
        'members':[{**member,'paid':decimal_string(paid[member['user_id']]),'share':decimal_string(shares[member['user_id']]),
            'balance':decimal_string(abs(balances[member['user_id']])), 'creditor':balances[member['user_id']]>0} for member in members],
        'transfers':transfers,'rounding_remainder':bool(remainder)}
