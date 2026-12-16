"""Unit tests for the pure helpers in ``generate_tools.py``.

The generator itself rewrites ``ofbiz_mcp/tools/*.py`` at import time, so its
``main()`` is never executed here. The helpers below are the parts that encode
policy (module grouping, tool/param naming, code rendering) and are cheap to
verify in isolation.
"""
from __future__ import annotations

import keyword
import sys
import unittest

import support

support.ensure_runtime()
sys.path.insert(0, str(support.APISERVER))

import generate_tools as gen  # noqa: E402


class ModuleForTests(unittest.TestCase):
    def test_known_services_land_in_their_domain(self):
        expected = {
            "createOrder": "order",
            "createQuote": "order",
            "createInvoice": "accounting",
            "createPayment": "accounting",
            "createProduct": "catalog",
            "createPerson": "party",
            "createShipment": "shipment",
            "createFacility": "inventory",
            "createProductionRun": "manufacturing",
            "createEmployee": "humanres",
            "createWorkEffort": "workeffort",
            "createCampaign": "marketing",
            "createContent": "content",
            "createEntity": "system",
        }
        for service, module in expected.items():
            with self.subTest(service=service):
                self.assertEqual(gen.module_for(service), module)

    def test_unknown_service_falls_back_to_common(self):
        self.assertEqual(gen.module_for("zzzNonsense"), gen.FALLBACK)

    def test_matching_is_case_insensitive_on_the_first_letter(self):
        self.assertEqual(gen.module_for("orderX"), "order")

    def test_rule_order_is_significant(self):
        # "Pack" must beat the catalog rule for a packing service.
        self.assertEqual(gen.module_for("createPack"), "shipment")


class ToolNameTests(unittest.TestCase):
    def test_short_names_are_unchanged(self):
        self.assertEqual(gen.tool_name("createOrder"), "createOrder")

    def test_exactly_64_chars_is_unchanged(self):
        name = "a" * 64
        self.assertEqual(gen.tool_name(name), name)

    def test_long_names_are_truncated_and_hashed_deterministically(self):
        name = "createSomething" + "x" * 100
        shortened = gen.tool_name(name)
        self.assertEqual(len(shortened), 64)
        self.assertTrue(shortened.startswith(name[:55]))
        self.assertEqual(gen.tool_name(name), shortened)

    def test_names_under_the_limit_are_not_hashed(self):
        self.assertNotIn("_", gen.tool_name("plainName"))


class PythonNameTests(unittest.TestCase):
    def test_plain_identifier_is_kept(self):
        self.assertEqual(gen.python_name("firstName", set()), "firstName")

    def test_non_word_characters_become_underscores(self):
        self.assertEqual(gen.python_name("order-id", set()), "order_id")
        self.assertEqual(gen.python_name("a.b c", set()), "a_b_c")

    def test_leading_underscores_are_stripped(self):
        self.assertEqual(gen.python_name("__x", set()), "x")

    def test_empty_result_becomes_param(self):
        self.assertEqual(gen.python_name("___", set()), "param")

    def test_leading_digit_gets_a_prefix(self):
        self.assertEqual(gen.python_name("123abc", set()), "p_123abc")

    def test_keywords_get_a_prefix(self):
        self.assertEqual(gen.python_name("class", set()), "p_class")
        self.assertEqual(gen.python_name("import", set()), "p_import")
        self.assertTrue(keyword.iskeyword("class"))

    def test_collisions_get_a_suffix(self):
        taken = {"x", "x_2"}
        self.assertEqual(gen.python_name("x", taken), "x_2_2")


class DocstringTests(unittest.TestCase):
    def test_whitespace_is_collapsed(self):
        self.assertEqual(
            gen.docstring({"serviceName": "s", "description": "  hello\n\n  world  "}),
            "hello world",
        )

    def test_missing_description_has_a_fallback(self):
        self.assertEqual(
            gen.docstring({"serviceName": "createOrder"}),
            "Execute the OFBiz service createOrder.",
        )


class RenderToolTests(unittest.TestCase):
    def test_framework_and_credential_params_are_not_exposed(self):
        code = gen.render_tool(
            {
                "serviceName": "createPerson",
                "description": "Creates a person",
                "inParams": ["firstName", "userLogin", "locale", "login.username"],
            }
        )
        self.assertIn("firstName: Any = None,", code)
        for forbidden in ("userLogin", "locale", "login.username", "login_"):
            self.assertNotIn(forbidden, code)

    def test_sanitised_params_are_renamed_back_for_ofbiz(self):
        code = gen.render_tool(
            {
                "serviceName": "doThing",
                "inParams": ["order-id", "class"],
            }
        )
        self.assertIn("order_id: Any = None,", code)
        self.assertIn("p_class: Any = None,", code)
        self.assertIn(
            "execute_service('doThing', locals(), "
            "{'order_id': 'order-id', 'p_class': 'class'})",
            code,
        )

    def test_valid_spelling_wins_over_a_sanitised_collision(self):
        code = gen.render_tool(
            {"serviceName": "doThing", "inParams": ["order_id", "order-id"]}
        )
        self.assertIn("order_id: Any = None,", code)
        self.assertIn("order_id_2: Any = None,", code)
        self.assertIn("{'order_id_2': 'order-id'}", code)

    def test_service_without_params_has_an_empty_signature(self):
        code = gen.render_tool({"serviceName": "ping", "inParams": []})
        self.assertIn("async def ping() -> Any:", code)
        self.assertIn("execute_service('ping', locals())", code)

    def test_dispatcher_forwards_service_name_and_payload(self):
        code = gen.render_tool(
            {
                "serviceName": "executeAnyOfbizService",
                "inParams": ["serviceName", "payload"],
            }
        )
        self.assertIn(
            "async def executeAnyOfbizService(serviceName: str, "
            "payload: dict[str, Any] | None = None) -> Any:",
            code,
        )
        self.assertIn(
            "return await execute_service(serviceName, payload or {})", code
        )

    def test_tool_decorator_disables_output_schema(self):
        code = gen.render_tool({"serviceName": "ping", "inParams": []})
        self.assertTrue(
            code.startswith(
                "@mcp.tool(name='ping', output_schema=None)\n"
            )
        )


if __name__ == "__main__":
    unittest.main()
