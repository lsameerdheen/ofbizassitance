"""Tests for the P2P reply verifier (R-P2P guard-rails)."""
from __future__ import annotations

import unittest

import support

support.bootstrap_path()

from systemonedecition import verify  # noqa: E402


class VerifyTests(unittest.TestCase):
    def test_clean_receipt_passes(self):
        ok, violations = verify({
            "intent": "goods_receipt",
            "ordered_quantity": 10,
            "received_quantity": 10,
            "over_receipt_tolerance": 0.0,
        })
        self.assertTrue(ok)
        self.assertEqual(violations, [])

    def test_over_receipt_violates_r_p2p_005(self):
        ok, violations = verify({
            "intent": "goods_receipt",
            "ordered_quantity": 10,
            "received_quantity": 11,
            "over_receipt_tolerance": 0.0,
        })
        self.assertFalse(ok)
        self.assertTrue(any("R-P2P-005" in v for v in violations))

    def test_over_receipt_within_tolerance_passes(self):
        ok, _ = verify({
            "intent": "goods_receipt",
            "ordered_quantity": 10,
            "received_quantity": 11,
            "over_receipt_tolerance": 0.10,
        })
        self.assertTrue(ok)

    def test_return_beyond_received_violates_r_p2p_006(self):
        ok, violations = verify({
            "intent": "vendor_return",
            "return_quantity": 5,
            "received_quantity": 3,
        })
        self.assertFalse(ok)
        self.assertTrue(any("R-P2P-006" in v for v in violations))

    def test_invoice_matched_beyond_received_violates_r_p2p_008(self):
        ok, violations = verify({
            "intent": "vendor_invoice",
            "invoice_amount": 100,
            "matched_quantity": 5,
            "received_quantity": 3,
        })
        self.assertFalse(ok)
        self.assertTrue(any("R-P2P-008" in v for v in violations))

    def test_debit_memo_above_invoice_violates_r_p2p_010(self):
        ok, violations = verify({
            "intent": "debit_memo",
            "debit_amount": 120,
            "invoice_amount": 100,
        })
        self.assertFalse(ok)
        self.assertTrue(any("R-P2P-010" in v for v in violations))

    def test_cancel_with_receipts_violates_r_p2p_004(self):
        ok, violations = verify({
            "intent": "cancel_po",
            "received_quantity": 2,
        })
        self.assertFalse(ok)
        self.assertTrue(any("R-P2P-004" in v for v in violations))

    def test_missing_intent_is_rejected(self):
        ok, violations = verify({"status": "success"})
        self.assertFalse(ok)
        self.assertIn("missing intent", violations)


if __name__ == "__main__":
    unittest.main()
