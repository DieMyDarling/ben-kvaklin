import json
import random
import unittest
from pathlib import Path

from ben.__main__ import run
from ben.verify import verify


def example(name):
    return json.loads((Path(__file__).parent / "examples" / (name + ".json")).read_text())


class Settlement(unittest.TestCase):
    def test_weekend(self):
        result = run(example("weekend"))
        self.assertEqual((result["total"], result["common"]), ("132", "120"))
        self.assertEqual([m["share"] for m in result["members"]], ["40", "40", "52"])
        self.assertEqual(result["transfers"], [
            dict(from_user_id="Bo", to_user_id="Ada", amount="10"),
            dict(from_user_id="Cy", to_user_id="Ada", amount="32")])

    def test_remainder(self):
        result = run(example("rounding"))
        self.assertEqual([m["share"] for m in result["members"]], ["33334", "33333", "33333"])

    def test_reversal(self):
        self.assertEqual(run(example("overpaid"))["transfers"], [
            dict(from_user_id="Jo", to_user_id="Sam", amount="2.75")])

    def test_reject(self):
        for patch in [dict(amount=0.1), dict(amount="0"), dict(payer_id="unknown"),
                      dict(beneficiary_id="Ada"), dict(currency="EUR"), dict(amount="1.000000001")]:
            bill = example("weekend")
            bill["purchases"][0].update(patch)
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                run(bill)

    def test_corruption(self):
        bill = example("weekend")
        result = run(bill)
        result["transfers"][0]["amount"] = "9.99"
        with self.assertRaises(ValueError):
            verify(bill, result)

    def test_replay(self):
        rng = random.Random(29)
        for _ in range(1000):
            ids = list(map(str, range(rng.randint(2, 12))))
            a, b = rng.sample(ids, 2)
            bill = dict(currency=rng.choice(["IDR", "USD", "KWD"]),
                        members=[dict(user_id=i) for i in ids],
                        purchases=[dict(payer_id=rng.choice(ids), amount=str(rng.randint(1, 9999)))
                                   for _ in range(rng.randrange(12))] +
                                  [dict(payer_id=a, beneficiary_id=b, amount="1.23")],
                        payments=[dict(sender_id=b, receiver_id=a, base_amount="0.875")])
            plan = run(bill)["transfers"]
            self.assertLess(len(plan), len(ids))
            bill["payments"].extend(dict(sender_id=t["from_user_id"], receiver_id=t["to_user_id"],
                                         base_amount=t["amount"]) for t in plan)
            self.assertEqual(run(bill)["transfers"], [])
