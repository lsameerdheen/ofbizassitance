import unittest

from assistant.ofbizassistant import (
    extract_form_spec,
    extract_structured_data,
    is_structured_reply,
    plain_chat_reply,
)
from assistant.systemonedecision import RouteDecision


class TestStructuredMetadata(unittest.TestCase):
    def test_extract_structured_data_from_domain_result(self):
        payload = {
            "reply": "New sales order created",
            "result": {
                "routed_to": "http://orders:8089/chat",
                "result": {
                    "status": "success",
                    "salesOrders": [
                        {"orderId": "WSCO10006", "statusId": "ORDER_APPROVED", "grandTotal": 0.0},
                        {"orderId": "DEMO10090", "statusId": "ORDER_APPROVED", "grandTotal": 50.85},
                    ],
                    "createdStamp": "ignored",
                },
            },
        }
        spec = extract_structured_data(payload)
        self.assertEqual(spec["title"], "Sales Orders")
        self.assertEqual(spec["subject"], "salesOrders")
        self.assertEqual(spec["columns"], ["orderId", "statusId", "grandTotal"])
        self.assertEqual(spec["count"], 2)

    def test_extract_structured_data_entity_fallback(self):
        spec = extract_structured_data({"result": {"entity": "Invoice", "rows": [{"invoiceId": "demo10001"}]}})
        self.assertEqual(spec["title"], "Invoices")
        self.assertEqual(spec["columns"], ["invoiceId"])

    def test_extract_structured_data_none_for_plain_reply(self):
        self.assertIsNone(extract_structured_data({"reply": "Order DEMO10090 is approved."}))
        self.assertIsNone(extract_structured_data({"result": {"status": "error", "message": "not found"}}))

    def test_extract_form_spec_from_clarification(self):
        decision = RouteDecision(route="clarify", domain="orders", missing_fields=["What is the order ID?"])
        spec = extract_form_spec({}, decision, "Please provide the order ID.")
        self.assertEqual(spec["fields"][0]["name"], "orderId")
        self.assertEqual(spec["submitLabel"], "Submit and say done")
        self.assertTrue(spec["messagePrefix"].startswith("Done."))

    def test_extract_form_spec_shipment_area_options(self):
        decision = RouteDecision(route="clarify", domain="fulfilment")
        spec = extract_form_spec(
            {},
            decision,
            "Please provide which shipment area this is about (outbound/picking, packing/carrier, delivery/receipt).",
        )
        self.assertEqual(spec["title"], "Clarify Shipment Area")
        self.assertIn("outbound/picking", spec["fields"][0]["options"])

    def test_extract_form_spec_none_for_business_reply(self):
        decision = RouteDecision(route="route", domain="shipment")
        self.assertIsNone(
            extract_form_spec({"result": {"status": "success", "shipmentId": "9998"}}, decision, "Shipment 9998 is in transit.")
        )

    def test_structured_dumps_are_replaced_with_plain_english(self):
        raw = "OFBiz demo Invoice records (2 shown): - partyIdFrom=Company, invoiceTypeId=SALES_INVOICE"
        dataset = {"title": "Invoices", "count": 2, "rows": [{"partyIdFrom": "Company"}]}
        self.assertTrue(is_structured_reply(raw))
        plain = plain_chat_reply(raw, dataset)
        self.assertIn("2 records for Invoices", plain)
        self.assertNotIn("partyIdFrom", plain)
        self.assertNotIn("SALES_INVOICE", plain)

    def test_plain_english_business_reply_is_preserved(self):
        reply = (
            "Order DEMO10090 (OFBiz demo data):\n"
            "- Order status: ORDER_APPROVED | type: SALES_ORDER | grand total: 50.85 USD\n"
            "- Associated shipment: 9998, status=SHIPMENT_INPUT, type=SALES_SHIPMENT\n"
            "Decision: Cancellation is NOT automatically recommended."
        )
        dataset = {"title": "Order Items", "count": 1, "rows": [{"orderId": "DEMO10090"}]}
        self.assertFalse(is_structured_reply(reply))
        self.assertEqual(plain_chat_reply(reply, dataset), reply)


if __name__ == "__main__":
    unittest.main()
