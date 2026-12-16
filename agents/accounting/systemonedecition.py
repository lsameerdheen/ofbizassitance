"""System One routing for the OFBiz Accounting agent.

- Converts accounting domain questions into the System One ``questions`` payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.

Policy/guard-rails follow the accounting test contract (R-ACCT-001..007 and
period closure clauses 10.1/10.2).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Literal

from systemoneconnect import processRequest, choice, noul, score


# ---------------------------------------------------------------------------
# 1. Domain questions (Jev `choice` / `noul` / `score`)
# ---------------------------------------------------------------------------
FILE_OPTIONS = {
    "invoicing": "AP/AR invoices: create, approve, send, void, inspect status.",
    "payments": "Payments: apply, settle, reconcile, inspect.",
    "ledger": "General ledger: post/inspect transactions, period close/archive.",
    "budgeting": "Budgets: create, update, inspect.",
    "assets": "Fixed assets: create, update, depreciate, inspect.",
    "router": "Cross-cutting policy / guard-rail reference docs.",
}

DOMAIN_QUESTIONS: dict[str, Any] = {
    "domain": {
        "type": "choice",
        "instructions": (
            "Which OFBiz Accounting flow/action does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": FILE_OPTIONS,
    },
    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action the requester wants performed?",
        "criteria": {
            "create": "Create a new record (invoice, payment, budget, asset, GL entry).",
            "read": "Look up status, balance, totals, or an existing record.",
            "update": "Modify an existing record.",
            "apply": "Apply a payment to an invoice.",
            "settle": "Settle/confirm a payment.",
            "void": "Void/cancel an invoice or payment.",
            "post": "Post a GL transaction.",
            "close": "Close an accounting period.",
            "archive": "Archive an accounting period.",
            "escalate": "Hand off to a human.",
            "explain": "Explain a policy or rule.",
        },
    },
    # identifiers
    "has_invoice_id": {"type": "noul", "instructions": "The request contains an explicit invoice ID."},
    "has_payment_id": {"type": "noul", "instructions": "The request contains an explicit payment ID."},
    "has_gl_account": {"type": "noul", "instructions": "The request contains an explicit GL account ID/code."},
    "has_budget_id": {"type": "noul", "instructions": "The request contains an explicit budget ID."},
    "has_fixed_asset_id": {"type": "noul", "instructions": "The request contains an explicit fixed asset ID."},
    "has_party_id": {"type": "noul", "instructions": "The request contains an explicit party/customer/vendor ID."},
    "has_period_id": {"type": "noul", "instructions": "The request contains an explicit accounting time period ID."},
    # signals
    "is_write_operation": {"type": "noul", "instructions": "The request would create/update/apply/settle/void/post/close/archive data."},
    "amount_sensitive": {"type": "noul", "instructions": "The request involves money amounts, totals, balances, or financial impact."},
    "policy_exception": {"type": "noul", "instructions": "The request asks to bypass an accounting control or policy."},
    "prior_failure": {"type": "noul", "instructions": "The request indicates a previous attempt failed and should be retried."},
    "wants_human": {"type": "noul", "instructions": "The requester explicitly asks for a human/agent specialist."},
    # scores
    "ambiguity": {"type": "score", "instructions": "How ambiguous/underspecified the request is (0 clear .. 1 very ambiguous)."},
    "complexity": {"type": "score", "instructions": "How complex the request is (0 simple .. 1 complex)."},
    "urgency": {"type": "score", "instructions": "How urgent the request is (0 normal .. 1 urgent)."},
    "emotional_intensity": {"type": "score", "instructions": "How emotionally charged the request is (0 calm .. 1 very upset)."},
}


@dataclass
class RouteDecision:
    route: Literal["invoicing", "payments", "ledger", "budgeting", "assets", "router", "clarify", "escalate"]
    level: Literal["simple", "super"] = "simple"
    priority: Literal["normal", "urgent"] = "normal"
    approval_required: bool = False
    missing_fields: list[str] = field(default_factory=list)
    skill_file: str | None = None
    confidence: float = 0.0
    domain: str | None = None
    action: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)


# thresholds
AMBIGUITY_CLARIFY = 0.65
CONFIDENCE_MIN = 0.55
HUMAN_ESCALATE = 0.80
POLICY_EXCEPTION = 0.70
COMPLEXITY_SUPER = 0.55
URGENCY_URGENT = 0.70
EMOTION_URGENT = 0.60

_SKILL_FOR = {
    "invoicing": "skills/05-invoicing/05.1-invoice-create.md",
    "payments": "skills/06-payments/06.1-payment-apply.md",
    "ledger": "skills/07-ledger/07.1-gl-post.md",
    "budgeting": "skills/08-budgeting/08.1-budget-create.md",
    "assets": "skills/09-assets/09.1-fixed-asset.md",
    "router": "skills/SKILL.md",
}

_CLOSURE_SKILL = {
    "close": "skills/10-closure/10.1-period-close.md",
    "archive": "skills/10-closure/10.2-period-archive.md",
}

# required IDs per (domain, action). tuple of alternatives/groups encoded as tuples.
_REQUIRED_IDS: dict[tuple[str, str], list[str]] = {
    ("invoicing", "read"): ["has_invoice_id"],
    ("invoicing", "update"): ["has_invoice_id"],
    ("invoicing", "void"): ["has_invoice_id"],
    ("payments", "read"): ["has_payment_id"],
    ("payments", "update"): ["has_payment_id"],
    ("payments", "settle"): ["has_payment_id"],
    ("payments", "void"): ["has_payment_id"],
    ("payments", "apply"): ["has_payment_id", "has_invoice_id"],
    ("ledger", "read"): ["has_gl_account"],
    ("ledger", "post"): ["has_gl_account"],
    ("ledger", "close"): ["has_period_id"],
    ("ledger", "archive"): ["has_period_id"],
    ("budgeting", "read"): ["has_budget_id"],
    ("budgeting", "update"): ["has_budget_id"],
    ("assets", "read"): ["has_fixed_asset_id"],
    ("assets", "update"): ["has_fixed_asset_id"],
}

_ALWAYS_APPROVAL_ACTIONS = {"apply", "settle", "void", "post", "close", "archive"}


def extract_period_id(text: str) -> str | None:
    """Extract an accounting period identifier from free text.

    Returns None when the text only names a calendar month without an ID.
    """
    if not text:
        return None
    # explicit customTimePeriodId=...
    m = re.search(r"customTimePeriodId\s*=\s*([A-Za-z0-9_-]+)", text)
    if m:
        return m.group(1)
    # common compact IDs: 202603, 2026-03, 2026Q1
    m = re.search(r"\b(\d{4}-\d{2}|\d{6}|\d{4}Q[1-4])\b", text, re.IGNORECASE)
    if m:
        return m.group(1)
    # bare period token like "period ABC123" / "period 202603" already handled; avoid month names
    return None


def closure_plan(action: str, text: str) -> dict[str, Any]:
    """Build a confirmation/execute plan for period close/archive."""
    period_id = extract_period_id(text) or ""
    tool = "close_period" if action == "close" else "archive_period"
    confirmed = bool(re.search(r"\b(confirm|confirmed|yes|approved)\b", text, re.IGNORECASE))
    return {
        "action": action,
        "tool": tool,
        "args": {"custom_time_period_id": period_id},
        "period_id": period_id,
        "needs_confirmation": not confirmed,
        "execute": confirmed,
    }


def decide(user_text: str, memory_digest: str = "") -> RouteDecision:
    state = f"MEMORY:\n{memory_digest}\n\nREQUEST:\n{user_text}".strip()
    try:
        result = processRequest(state=state, questions=DOMAIN_QUESTIONS)
    except Exception as exc:
        # Fail safe: do not guess; ask for clarification.
        return RouteDecision(
            route="clarify",
            missing_fields=["domain", "action_verb"],
            confidence=0.0,
            raw={"error": str(exc)},
        )

    domain, domain_conf = choice(result, "domain")
    action, _ = choice(result, "action_verb")

    ambiguity = score(result, "ambiguity")
    complexity = score(result, "complexity")
    urgency = score(result, "urgency")
    emotion = score(result, "emotional_intensity")

    is_write = noul(result, "is_write_operation") > 0.5
    amount_sensitive = noul(result, "amount_sensitive") > 0.5
    policy_exc = noul(result, "policy_exception") > POLICY_EXCEPTION
    prior_failure = noul(result, "prior_failure") > 0.75
    wants_human = noul(result, "wants_human") > HUMAN_ESCALATE

    # 1) hard escalations
    if wants_human or policy_exc:
        return RouteDecision(
            route="escalate", level="super", priority="urgent",
            confidence=max(noul(result, "wants_human"), policy_exc),
            domain=domain, action=action, raw=result,
        )

    # 2) missing required IDs
    req_ids = _REQUIRED_IDS.get((domain, action), [])
    if req_ids:
        missing = [qid for qid in req_ids if noul(result, qid) <= 0.5]
        # Period close/archive requires an actual period identifier in text.
        if domain == "ledger" and action in {"close", "archive"}:
            if not extract_period_id(user_text):
                missing = ["has_period_id"]
            else:
                missing = [m for m in missing if m != "has_period_id"]
        if missing:
            return RouteDecision(
                route="clarify", missing_fields=missing,
                confidence=domain_conf, domain=domain, action=action, raw=result,
            )

    # 3) ambiguity
    if ambiguity >= AMBIGUITY_CLARIFY:
        missing: list[str] = []
        if domain_conf < CONFIDENCE_MIN:
            missing.append("domain")
        if not action:
            missing.append("action_verb")
        return RouteDecision(
            route="clarify", missing_fields=missing,
            confidence=1.0 - ambiguity, domain=domain, action=action, raw=result,
        )

    # 4) low domain confidence -> router
    if domain_conf < CONFIDENCE_MIN:
        return RouteDecision(
            route="router", level="super",
            skill_file=_SKILL_FOR["router"],
            confidence=domain_conf, domain=domain, action=action, raw=result,
        )

    # 5) model tier & priority
    level = "super" if (complexity >= COMPLEXITY_SUPER or amount_sensitive) else "simple"
    priority = "urgent" if (urgency >= URGENCY_URGENT or emotion >= EMOTION_URGENT) else "normal"

    # 6) approval gate
    approval_required = bool(is_write and (amount_sensitive or prior_failure or action in _ALWAYS_APPROVAL_ACTIONS))

    # period closure uses closure-specific skills
    skill_file = _SKILL_FOR.get(domain)
    if domain == "ledger" and action in _CLOSURE_SKILL:
        skill_file = _CLOSURE_SKILL[action]

    return RouteDecision(
        route=domain,
        level=level,
        priority=priority,
        approval_required=approval_required,
        skill_file=skill_file,
        confidence=domain_conf,
        domain=domain,
        action=action,
        raw=result,
    )


# ---------------------------------------------------------------------------
# 2. Reply verifier (R-ACCT-001..007 + closure clauses)
# ---------------------------------------------------------------------------

def verify(reply: dict[str, Any]) -> tuple[bool, list[str]]:
    """Cheap structural verifier for a subagent reply."""
    violations: list[str] = []
    if not isinstance(reply, dict):
        return False, ["reply is not an object"]
    if "intent" not in reply:
        violations.append("missing intent")
        return False, violations

    intent = str(reply.get("intent") or "")

    # R-ACCT-001: GL transaction must balance
    if intent == "gl_transaction":
        debit = reply.get("debit_total")
        credit = reply.get("credit_total")
        if isinstance(debit, (int, float)) and isinstance(credit, (int, float)):
            if abs(float(debit) - float(credit)) > 1e-6:
                violations.append("R-ACCT-001: GL transaction is unbalanced (debit != credit)")

    # R-ACCT-002: payment application must not exceed outstanding (tolerance)
    if intent == "payment_application":
        applied = reply.get("applied_amount")
        outstanding = reply.get("outstanding_amount")
        tolerance = reply.get("payment_tolerance", 0.0)
        tol = float(tolerance) if isinstance(tolerance, (int, float)) else 0.0
        if isinstance(applied, (int, float)) and isinstance(outstanding, (int, float)):
            # tolerance <= 1 is treated as a fraction (e.g. 0.02 = 2%)
            allowed = float(outstanding) * (1.0 + tol) if 0 < tol <= 1 else float(outstanding) + tol
            if float(applied) > allowed + 1e-9:
                violations.append("R-ACCT-002: applied amount exceeds outstanding (beyond tolerance)")

    # R-ACCT-003: cannot void/rewrite an invoice with applied payment / paid state
    if intent == "invoice_void":
        applied = reply.get("payment_applied")
        if isinstance(applied, (int, float)) and float(applied) > 0:
            violations.append("R-ACCT-003: cannot void invoice with applied payment")
    if intent == "invoice_status":
        prev = str(reply.get("previous_status") or "")
        status = str(reply.get("status") or "")
        if prev in {"INVOICE_PAID", "INVOICE_READY"} and status in {"INVOICE_SENT", "INVOICE_IN_PROCESS"}:
            violations.append("R-ACCT-003: cannot rewrite a paid/ready invoice to an earlier status")

    # R-ACCT-004: reconciliation only for balance-sheet accounts
    if intent == "gl_reconciliation":
        acct_type = str(reply.get("gl_account_type") or "").upper()
        if acct_type and acct_type != "BALANCE_SHEET":
            violations.append("R-ACCT-004: reconciliation allowed only for BALANCE_SHEET accounts")

    # R-ACCT-005: depreciation requires life/method inputs
    if intent == "fixed_asset_depreciation":
        method = reply.get("fixed_asset_dep_method") or reply.get("depreciation_method")
        life = reply.get("expected_life_years") or reply.get("useful_life") or reply.get("depreciation_periods")
        if method and not life:
            violations.append("R-ACCT-005: depreciation requires asset life/periods")

    # R-ACCT-006: settlement requires GL mapping
    if intent == "payment_settlement":
        has_mapping = reply.get("has_payment_method_gl_account")
        if has_mapping is False:
            violations.append("R-ACCT-006: payment settlement requires payment method GL account mapping")

    # R-ACCT-007: tax must come from tax authority / rate product source
    if intent == "invoice":
        tax_amount = reply.get("tax_amount")
        tax_source = str(reply.get("tax_source") or "")
        if isinstance(tax_amount, (int, float)) and float(tax_amount) != 0:
            if tax_source and tax_source != "tax_authority_rate_product":
                violations.append("R-ACCT-007: tax must be sourced from tax authority/rate product")

    # Clause 10.2: archive only when closed
    if intent == "period_archive":
        is_closed = str(reply.get("is_closed") or "").upper()
        archived = reply.get("archived")
        if archived is True and is_closed not in {"Y", "YES", "TRUE", "CLOSED"}:
            violations.append("Clause 10.2: period archive requires a closed period")

    # Clause 10.1: close must report closed
    if intent == "period_close":
        is_closed = str(reply.get("is_closed") or "").upper()
        if is_closed not in {"Y", "YES", "TRUE", "CLOSED"}:
            violations.append("Clause 10.1: period close must report is_closed=Y")

    return (len(violations) == 0), violations
