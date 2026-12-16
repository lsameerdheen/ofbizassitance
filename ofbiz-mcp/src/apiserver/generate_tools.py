#!/usr/bin/env python3
"""Generate one @mcp.tool per OFBiz service, grouped into domain modules.

Usage:  python generate_tools.py [serviceslist.json]

Rerun whenever the OFBiz service list changes. Everything in ofbiz_mcp/tools/ is
overwritten, so do not edit those files by hand.
"""

import hashlib
import json
import keyword
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "ofbiz_mcp" / "tools"
DISPATCHER = "executeAnyOfbizService"

# Supplied by OFBiz or by the dispatcher's authenticated session. They are never
# exposed, so a model cannot pass credentials or impersonate another userLogin.
FRAMEWORK_PARAMS = {"jobTrackerId", "locale", "timeZone", "userLogin", "visualTheme"}
CREDENTIAL_PREFIX = "login."

# The service list has no component information, so modules are chosen from the
# service name. The first matching rule wins, which makes the order significant.
# This only affects which file a tool lives in, not how it runs.
RULES = [
    ("manufacturing", r"ProductionRun|Manufactur|Routing|Bom(?![a-z])|BOM|Mrp|MRP|TechData|CostComponentCalc"),
    ("humanres", r"Empl|Employ|PayGrade|PayHistory|PayrollPreference|Payroll|Benefit|PerfReview|PerfRating|PartySkill|PartyQual|PartyResume|JobRequisition|JobInterview|Training|Leave(?![a-z])|EmplLeave|Termination|UnemploymentClaim|PerformanceNote|SalaryStep|Responsibility"),
    ("accounting", r"Acctg|Account|Invoice|Payment|FinAccount|Gl[A-Z]|Billing|Budget|FixedAsset|Tax|Gateway|CreditCard|GiftCard|Eft|PayPal|Paypal|Ccard|CC[A-Z]|Agreement|Deduction|Rate[A-Z]|RateAmount|Check(?=Run)|Ledger|FinancialAccount|PeriodClosing|TimePeriod|Cheque|Depreciation|AuthorizeNet|Cybersource|Orbital|SagePay|SecurePay|PcCharge|ClearCommerce|Verisign|Worldpay|Ideal(?![a-z])|EBay(?=.*Pay)"),
    ("shipment", r"Shipment|Shipping|Picklist|PickList|Carrier|Delivery|Ups[A-Z]|Fedex|FedEx|Usps|USPS|Dhl|DHL|Pack(?![a-z])|PackBulk|Packing|ItemIssuance|IssueOrderItem|ReturnReceipt"),
    ("inventory", r"Inventory|Facility|Warehouse|Stock|Lot(?![a-z])|Transfer|Reserv|Requirement|CycleCount|PhysicalInventory|Container|Receive"),
    ("order", r"Order|Quote|Return|ShoppingCart|Cart(?![a-z])|ShoppingList|CustRequest|Allocation|Subscription|SalesOpportunity|SalesForecast"),
    ("marketing", r"Marketing|Campaign|ContactList|Tracking|Segment|SfaMerge|Lead(?![a-z])|VCard"),
    ("workeffort", r"WorkEffort|Timesheet|TimeSheet|TimeEntry|Project|Task|ICalendar|Calendar|Phase|CommunicationEventWork"),
    ("catalog", r"Product|Catalog|Category|Prod[A-Z]|Price|Promo|Config|Feature|Store(?![a-z])|ProductStore|GoodIdentification|Keyword|Review|CostComponent|Vendor"),
    ("content", r"Content|DataResource|Document|Survey|WebSite|Website|Blog|Forum|ElectronicText|ImageData|File|Upload|Image|Portal|Portlet|Cms|Wiki|Template|Layout|Mime"),
    ("party", r"Party|Person|Group|Contact|Postal|Telecom|Email|EMail|Address|UserLogin|userLogin|Login|Password|Role|Communication|CommEvent|Customer|Supplier|Visitor|Affiliate|FtpAddress"),
    ("system", r"Entity|Security|Permission|Job|Service|Visit|ServerHit|Server|Cache|Lucene|Solr|Index|Test|test|Temporal|Geo|Uom|Enum|Status|Note|Custom|Property|Locale|TimeZone|SystemInfo|Webtools|Data"),
]
FALLBACK = "common"


def module_for(service: str) -> str:
    capitalised = service[:1].upper() + service[1:]
    for module, pattern in RULES:
        if re.search(pattern, capitalised):
            return module
    return FALLBACK


def tool_name(service: str) -> str:
    """Most LLM APIs cap tool names at 64 characters."""
    if len(service) <= 64:
        return service
    digest = hashlib.sha1(service.encode()).hexdigest()[:8]
    return f"{service[:55]}_{digest}"


def python_name(param: str, taken: set) -> str:
    name = re.sub(r"\W", "_", param.strip()).lstrip("_") or "param"
    if name[0].isdigit() or keyword.iskeyword(name):
        name = f"p_{name}"
    while name in taken:
        name += "_2"
    return name


def docstring(service: dict) -> str:
    text = " ".join(service.get("description", "").split())
    return text or f"Execute the OFBiz service {service['serviceName']}."


def render_tool(service: dict) -> str:
    original = service["serviceName"]
    name = tool_name(original)
    params = [
        p for p in service.get("inParams", [])
        if p not in FRAMEWORK_PARAMS and not p.startswith(CREDENTIAL_PREFIX)
    ]
    # Valid names claim their spelling first, so sanitised ones cannot take it.
    taken = {p for p in params if p.isidentifier() and not keyword.iskeyword(p) and not p.startswith("_")}
    names, renames = [], {}
    for param in params:
        if param in taken:
            names.append(param)
            continue
        safe = python_name(param, taken)
        taken.add(safe)
        names.append(safe)
        if safe != param.strip():
            renames[safe] = param.strip()

    lines = [f"@mcp.tool(name={name!r}, output_schema=None)"]

    if original == DISPATCHER:
        # The dispatcher itself: forward its two arguments without wrapping twice.
        lines += [
            f"async def {name}(serviceName: str, payload: dict[str, Any] | None = None) -> Any:",
            f"    {docstring(service)!r}",
            "    return await execute_service(serviceName, payload or {})",
        ]
        return "\n".join(lines) + "\n"

    if names:
        lines.append(f"async def {name}(")
        lines += [f"    {n}: Any = None," for n in names]
        lines.append(") -> Any:")
    else:
        lines.append(f"async def {name}() -> Any:")
    lines.append(f"    {docstring(service)!r}")
    extra = f", {renames!r}" if renames else ""
    # locals() is read before anything else is assigned: it is exactly the arguments.
    lines.append(f"    return await execute_service({original!r}, locals(){extra})")
    return "\n".join(lines) + "\n"


HEADER = '''# AUTO-GENERATED by generate_tools.py. Do not edit by hand.
"""OFBiz {module} tools ({count} services)."""

from typing import Any

from ..app import mcp
from ..client import execute_service
'''

INIT = '''# AUTO-GENERATED by generate_tools.py. Do not edit by hand.
"""Imports the tool modules. Importing a module registers its @mcp.tool functions."""

import importlib

from ..app import mcp

# module name -> tool names it registers
MODULES: dict[str, tuple[str, ...]] = {registry}


def load_tools(modules: list[str] | None = None, tools: list[str] | None = None) -> list[str]:
    """Register tools and return their names. Empty filters mean everything."""
    selected = modules or list(MODULES)
    unknown = sorted(set(selected) - set(MODULES))
    if unknown:
        raise ValueError(f"Unknown modules {{unknown}}. Available: {{sorted(MODULES)}}")

    names: list[str] = []
    for module in selected:
        importlib.import_module(f"{{__name__}}.{{module}}")
        names.extend(MODULES[module])

    if tools:
        missing = sorted(set(tools) - set(names))
        if missing:
            raise ValueError(f"Tools not found in the loaded modules: {{missing}}")
        # Hides every other tool: it is neither listed nor callable.
        mcp.enable(names=set(tools), components={{"tool"}}, only=True)
        names = [n for n in names if n in set(tools)]
    return names
'''


def main() -> None:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "serviceslist.json"
    document = json.loads(source.read_text(encoding="utf-8"))
    services = document["data"]["services"]

    grouped = defaultdict(list)
    for service in services:
        if not service["serviceName"].isidentifier() or keyword.iskeyword(service["serviceName"]):
            sys.exit(f"Not a valid tool name: {service['serviceName']!r}")
        grouped[module_for(service["serviceName"])].append(service)

    names = [tool_name(s["serviceName"]) for s in services]
    if len(set(names)) != len(names):
        sys.exit("Duplicate tool names in the service list")
    reserved = {"mcp", "execute_service", "Any", "locals"} & set(names)
    if reserved:
        sys.exit(f"Service names clash with generated code: {sorted(reserved)}")

    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.py"):
        old.unlink()

    registry = []
    for module in sorted(grouped):
        items = sorted(grouped[module], key=lambda s: s["serviceName"])
        code = HEADER.format(module=module, count=len(items))
        code += "".join("\n\n" + render_tool(s) for s in items)
        (OUT / f"{module}.py").write_text(code, encoding="utf-8")
        listed = "".join(f"        {tool_name(s['serviceName'])!r},\n" for s in items)
        registry.append(f"    {module!r}: (\n{listed}    ),\n")
        print(f"{module:15} {len(items):5}")

    (OUT / "__init__.py").write_text(
        INIT.format(registry="{\n" + "".join(registry) + "}"), encoding="utf-8"
    )
    print(f"{'TOTAL':15} {len(services):5}")


if __name__ == "__main__":
    main()
