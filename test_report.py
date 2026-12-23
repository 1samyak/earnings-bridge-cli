import unittest
import json
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

from earnings_bridge_cli import analyze


class TestReport(unittest.TestCase):
    def fixture(self):
        return json.loads(Path(__file__).with_name("example.json").read_text())

    def test_bridge(self):
        r=analyze(self.fixture());self.assertEqual(r["adjusted_net_from_components"],Decimal(765));self.assertTrue(r["bridge_reconciled"])
    def test_inconsistent_reported_net(self):
        d=self.fixture();d["reported_net"]=751;r=analyze(d)
        self.assertFalse(r["bridge_reconciled"])
        self.assertNotEqual(r["adjusted_net_from_components"],r["adjusted_net_from_reported"])
    def test_tax_rate_range(self):
        d=self.fixture();d["adjustments"][0]["tax_rate"]=1.1
        with self.assertRaises(ValueError):analyze(d)
    def test_tax_required(self):
        d=self.fixture();del d["adjustments"][0]["tax_rate"]
        with self.assertRaises(ValueError):analyze(d)
    def test_both_tax_options(self):
        d=self.fixture();d["adjustments"][0]["tax_expense_change"]=20
        with self.assertRaises(ValueError):analyze(d)
    def test_duplicate(self):
        d=self.fixture();d["adjustments"].append(d["adjustments"][0])
        with self.assertRaises(ValueError):analyze(d)
    def test_no_adjustments(self):
        d=self.fixture();d["adjustments"]=[];self.assertEqual(analyze(d)["adjusted_net_from_reported"],Decimal(750))

if __name__ == "__main__":
    unittest.main()
