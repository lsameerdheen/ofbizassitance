"""System One routing for the OFBiz Security domain agent.

- Converts identity / access questions into the System One ``questions`` payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.

The domain document (``docdev/security_domain.md``) carries a table catalogue
only and states no business rules, so ``verify()`` only enforces the R-SEC
structural invariants that are derived from OFBiz entity constraints. Every
``R-SEC-001``..``R-SEC-006`` rule is ``TODO-REVIEW`` until a domain expert signs
off (see ``skills/_shared/02-guard-rails.md``). ``R-SEC-IMM`` and ``R-SEC-000``
are ``common``.
"""

from __future__ import annotations

import calendar
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Literal

from systemoneconnect import processRequest, choice, noul, score

# --------------------------------------------------------------------------
# 1. Domain questions (Jev `choice` / `noul` / `score`)
# --------------------------------------------------------------------------

DOMAIN_QUESTIONS: dict[str, Any] = {
    # ------------------------------------------------------------------
    # ROUTING - which subagent owns this request?
    # ------------------------------------------------------------------
    "domain": {
        "type": "choice",
        "instructions": (
            "Which OFBiz security flow does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": {
            "identity": "Create or maintain user logins, security groups and the permission catalogue.",
            "access":   "Assign a user to a security group, revoke access, or audit login history.",
            "router":   "Cross-cutting policy / guard-rail reference docs.",
        },
    },

    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action the requester wants performed?",
        "criteria": {
            "create_user_login":              "Create a user login.",
            "update_user_login":              "Change a user login's security settings.",
            "create_security_group":          "Create a security group.",
            "update_security_group":          "Rename or re-describe a security group.",
            "create_security_permission":     "Create a catalogue-level security permission.",
            "create_security_group_permission": "Grant a catalogue permission to a security group.",
            "assign_user_security_group":     "Add a user login to a security group.",
            "remove_user_security_group":     "Remove a user login from a security group.",
            "audit_user_login_history":       "Read the login history / audit trail.",
            "deactivate_login":               "Close or deactivate a user login.",
            "archive_audit_log":              "Archive / export the login audit log.",
            "read":                           "Look up a login, group, permission or assignment.",
            "escalate":                       "Hand off to a human or another team.",
            "explain":                        "Explain a policy, rule, or how the system works.",
        },
    },

    # ------------------------------------------------------------------
    # IDENTIFIERS - does the request carry the IDs needed to act?
    # ------------------------------------------------------------------
    "has_user_login_id": {
        "type": "noul",
        "instructions": "The request names the user login ID (userLoginId).",
    },
    "has_party_id": {
        "type": "noul",
        "instructions": "The request names the person / party behind the login (partyId).",
    },
    "has_group_id": {
        "type": "noul",
        "instructions": "The request names the security group ID.",
    },
    "has_permission_id": {
        "type": "noul",
        "instructions": "The request names the security permission ID.",
    },
    "has_audit_window": {
        "type": "noul",
        "instructions": "The request names an explicit audit window (from/to dates or a month).",
    },

    # ------------------------------------------------------------------
    # WRITE-PATH GATES - approval and guard-rail preconditions
    # ------------------------------------------------------------------
    "is_write_operation": {
        "type": "noul",
        "instructions": (
            "Executing this request would create or modify an ERP security record "
            "(i.e. not a read-only query)."
        ),
    },
    "credential_sensitive": {
        "type": "noul",
        "instructions": (
            "The request involves a password, password hint, session or other "
            "credential material, so a wrong result is a security incident."
        ),
    },
    "policy_exception": {
        "type": "noul",
        "instructions": (
            "The request asks for an exception to a stated security policy (e.g. "
            "delete a user_login row, delete or rewrite login history, enable a "
            "login with no security group, grant a permission that is not in "
            "security_permission, or both change permissions and read the audit "
            "trail in the same turn)."
        ),
    },
    "prior_failure": {
        "type": "noul",
        "instructions": (
            "The requester indicates they have already tried to resolve this and "
            "failed, or that this is a repeat issue."
        ),
    },
    "wants_human": {
        "type": "noul",
        "instructions": (
            "The requester explicitly asks to speak with a human, or expresses "
            "distrust of automated responses."
        ),
    },

    # ------------------------------------------------------------------
    # SCORES - gradable quantities used for thresholding, not routing
    # ------------------------------------------------------------------
    "complexity": {
        "type": "score",
        "instructions": "How much analysis, planning, or multi-step reasoning does this request need?",
        "criteria": [
            "single lookup or definition",
            "needs comparison or a few steps",
            "multi-step analysis or planning",
            "needs code, design, or deep reasoning",
        ],
    },
    "urgency": {
        "type": "score",
        "instructions": "How time-sensitive is the request?",
        "criteria": [
            "no deadline",
            "can wait until this week",
            "needs attention today",
            "immediate action required (suspected compromise or wrong access)",
        ],
    },
    "ambiguity": {
        "type": "score",
        "instructions": "How ambiguous is the request?",
        "criteria": [
            "fully specified",
            "minor detail missing but inferable",
            "key identifier or intent unclear",
            "critical identifier or intent missing",
        ],
    },
    "emotional_intensity": {
        "type": "score",
        "instructions": "How emotionally charged is the language?",
        "criteria": [
            "neutral and factual",
            "slightly concerned",
            "frustrated or anxious",
            "hostile, accusatory, or threatening escalation",
        ],
    },
}


# --------------------------------------------------------------------------
# 2. Deterministic policy: compose atomic Jev answers into a route
# --------------------------------------------------------------------------

@dataclass
class RouteDecision:
    route: Literal[
        "identity", "access", "router", "clarify", "escalate"
    ] = "clarify"
    level: Literal["simple", "super"] = "simple"
    priority: Literal["normal", "urgent"] = "normal"
    approval_required: bool = False
    missing_fields: list[str] = field(default_factory=list)
    skill_file: str | None = None
    confidence: float = 0.0
    domain: str | None = None
    action: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)


# --- thresholds (tune with real data) --------------------------------------
AMBIGUITY_CLARIFY   = 0.65
CONFIDENCE_MIN      = 0.55
HUMAN_ESCALATE      = 0.80
POLICY_EXCEPTION    = 0.70
COMPLEXITY_SUPER    = 0.55
URGENCY_URGENT      = 0.70
EMOTION_URGENT      = 0.60

_SKILL_FOR = {
    "identity": "skills/05-identity/05.1-user-login-create.md",
    "access":   "skills/06-access/06.1-user-security-group.md",
    "router":   "skills/SKILL.md",
}

# Clauses 7.1 / 7.2 are orchestrator-owned and always act on one explicit
# login / audit window, so they get their own skill file.
_CLOSURE_SKILL = {
    "deactivate_login":  "skills/07-closure/07.1-login-deactivate.md",
    "archive_audit_log": "skills/07-closure/07.2-audit-archive.md",
}
_CLOSURE_TOOL = {
    "deactivate_login":  "deactivate_login",
    "archive_audit_log": "archive_audit_log",
}
_CLOSURE_ACTIONS = ("deactivate_login", "archive_audit_log")

# Explicit confirmation for a pending closure.
_CONFIRM_RE = re.compile(
    r"\b(?:yes|yeah|yep|confirm(?:ed)?|approve[d]?|proceed|"
    r"go\s+ahead|do\s+it|ok(?:ay)?)\b",
    re.IGNORECASE,
)

_ISO_DATE = r"(20\d{2}-\d{2}-\d{2})"
_DATE_RANGE_RE = re.compile(
    _ISO_DATE + r"\s*(?:to|through|until|and|-|–)\s*" + _ISO_DATE + r"\b",
    re.IGNORECASE,
)
_MONTH_RE = re.compile(r"\b(20\d{2})[-/](0[1-9]|1[0-2])\b")
_DAYS_RE = re.compile(r"\blast\s+(\d{1,3})\s+days?\b", re.IGNORECASE)

_LOGIN_TOKEN_RE = re.compile(
    r"\b(?:user\s*login(?:\s*id)?|userloginid|login(?:\s*id)?|"
    r"user(?:name)?|account)\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_.@\-]{2,60})\b",
    re.IGNORECASE,
)
_LOGIN_BARE_RE = re.compile(r"\b(UL\d{4,}|LOGIN-\d{3,})\b", re.IGNORECASE)
_GROUP_TOKEN_RE = re.compile(
    r"\b(?:security\s*group|group(?:\s*id)?)\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_\-]{2,30})\b",
    re.IGNORECASE,
)
_GROUP_BARE_RE = re.compile(r"\b(SG[A-Z0-9_]{2,}|SECGRP-\d{2,})\b", re.IGNORECASE)
_PERMISSION_TOKEN_RE = re.compile(
    r"\b(?:security\s*permission|permission(?:\s*id)?)\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_.\-]{3,60})\b",
    re.IGNORECASE,
)
_PERMISSION_BARE_RE = re.compile(
    r"\b((?:OFBTOOLS|PARTYMGR|CATALOG|ORDERMGR|ACCTG|HUMANRES|SECURITY|CONTENTMGR)"
    r"_[A-Z0-9_]+|PERM_[A-Z0-9_]+)\b"
)

_LOGIN_STOPWORDS = {
    "the", "a", "an", "this", "that", "for", "of", "to", "with", "and",
    "user", "login", "id", "userloginid", "username", "account", "create",
    "deactivate", "disable", "close", "enable", "update", "change", "reset",
    "security", "group", "permission", "audit", "history", "archive",
}
_GROUP_STOPWORDS = {
    "the", "a", "an", "this", "that", "for", "of", "to", "with", "and",
    "security", "group", "id", "create", "update", "assign", "add", "remove",
    "permission", "grant", "revoke", "login", "user", "new",
}
_PERMISSION_STOPWORDS = {
    "the", "a", "an", "this", "that", "for", "of", "to", "with", "and",
    "security", "permission", "id", "create", "update", "group", "grant",
    "assign", "login", "user", "new",
}


def extract_period(user_text: str) -> tuple[str | None, str | None]:
    """Return (from_date, thru_date) from an explicit window in the text."""
    if not user_text:
        return None, None
    m = _DATE_RANGE_RE.search(user_text)
    if m:
        return m.group(1), m.group(2)
    m = _MONTH_RE.search(user_text)
    if m:
        year, month = int(m.group(1)), int(m.group(2))
        last = calendar.monthrange(year, month)[1]
        return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last:02d}"
    return None, None


def default_audit_window(days: int = 90) -> tuple[str, str]:
    """Return a default (from_date, thru_date) window ending today."""
    today = datetime.utcnow().date()
    start = today - timedelta(days=max(1, int(days)))
    return start.isoformat(), today.isoformat()


def _first_id(text: str, token_re: re.Pattern[str], bare_re: re.Pattern[str],
              stopwords: set[str]) -> str | None:
    if not text:
        return None
    for m in token_re.finditer(text):
        candidate = m.group(1).rstrip(".,;:)")
        if candidate.lower() not in stopwords:
            return candidate
    m = bare_re.search(text)
    return m.group(1) if m else None


def extract_user_login_id(user_text: str) -> str | None:
    """Return the explicit userLoginId in ``user_text``, if any."""
    return _first_id(user_text, _LOGIN_TOKEN_RE, _LOGIN_BARE_RE, _LOGIN_STOPWORDS)


def extract_group_id(user_text: str) -> str | None:
    """Return the explicit security group ID in ``user_text``, if any."""
    return _first_id(user_text, _GROUP_TOKEN_RE, _GROUP_BARE_RE, _GROUP_STOPWORDS)


def extract_permission_id(user_text: str) -> str | None:
    """Return the explicit security permission ID in ``user_text``, if any."""
    return _first_id(
        user_text, _PERMISSION_TOKEN_RE, _PERMISSION_BARE_RE, _PERMISSION_STOPWORDS
    )


def extract_audit_window(user_text: str) -> tuple[str | None, str | None]:
    """Return an explicit audit window, or a ``last N days`` window."""
    from_date, thru_date = extract_period(user_text)
    if from_date and thru_date:
        return from_date, thru_date
    m = _DAYS_RE.search(user_text or "")
    if m:
        return default_audit_window(int(m.group(1)))
    return None, None


def is_confirmation(user_text: str) -> bool:
    """True when the message explicitly confirms a pending action."""
    return bool(_CONFIRM_RE.search(user_text or ""))


def closure_plan(action: str, user_text: str, *, approved: bool | None = None) -> dict:
    """Deterministic plan for Clause 7.1 / 7.2.

    Returns one of::

        {"needs_login": True} / {"needs_window": True}
        {"needs_confirmation": True, "tool": ..., "args": {...}}
        {"execute": True, "tool": ..., "args": {...}}
    """
    tool = _CLOSURE_TOOL.get(action)
    if tool is None:
        return {}

    if action == "deactivate_login":
        user_login_id = extract_user_login_id(user_text)
        if not user_login_id:
            return {"needs_login": True}
        args: dict[str, Any] = {"user_login_id": user_login_id}
    else:  # archive_audit_log - read-only snapshot, never a delete
        user_login_id = extract_user_login_id(user_text)
        from_date, thru_date = extract_audit_window(user_text)
        if not user_login_id and not from_date:
            return {"needs_window": True}
        args = {}
        if from_date and thru_date:
            args["from_date"] = from_date
            args["thru_date"] = thru_date
        if user_login_id:
            args["user_login_id"] = user_login_id

    if approved is None:
        approved = is_confirmation(user_text)
    if not approved:
        return {"needs_confirmation": True, "tool": tool, "args": args}
    return {"execute": True, "tool": tool, "args": args}


_REQUIRED_IDS: dict[tuple[str, str], tuple[str, ...]] = {
    ("identity", "read"):                            ("has_user_login_id",),
    ("identity", "update_user_login"):               ("has_user_login_id",),
    ("identity", "update_security_group"):           ("has_group_id",),
    ("identity", "create_security_group_permission"):
        ("has_group_id", "has_permission_id"),
    ("access", "read"):                              ("has_user_login_id",),
    ("access", "assign_user_security_group"):
        ("has_user_login_id", "has_group_id"),
    ("access", "remove_user_security_group"):
        ("has_user_login_id", "has_group_id"),
    ("access", "audit_user_login_history"):          ("has_audit_window",),
}

# Actions that must be confirmed by a human regardless of anything else
# (security_domain.md "Routing policy" + R-SEC-000).
_APPROVAL_ACTIONS = {
    "create_user_login",
    "create_security_group",
    "create_security_group_permission",
    "assign_user_security_group",
    "deactivate_login",
    "archive_audit_log",
}


def decide(user_text: str, memory_digest: str = "") -> RouteDecision:
    state = f"MEMORY:\n{memory_digest}\n\nREQUEST:\n{user_text}".strip()
    result = processRequest(state=state, questions=DOMAIN_QUESTIONS)

    domain, domain_conf = choice(result, "domain")
    action, _ = choice(result, "action_verb")

    ambiguity = score(result, "ambiguity")
    complexity = score(result, "complexity")
    urgency = score(result, "urgency")
    emotion = score(result, "emotional_intensity")

    is_write = noul(result, "is_write_operation") > 0.5
    credential = noul(result, "credential_sensitive") > 0.5
    policy_exc = noul(result, "policy_exception") > POLICY_EXCEPTION
    prior_failure = noul(result, "prior_failure") > 0.75
    wants_human = noul(result, "wants_human") > HUMAN_ESCALATE

    # 1) Hard escalations ----------------------------------------------------
    if wants_human or policy_exc:
        return RouteDecision(
            route="escalate", level="super", priority="urgent",
            confidence=max(noul(result, "wants_human"), policy_exc),
            domain=domain, action=action, raw=result,
        )

    # 2) Missing required IDs for the identified domain/action -> clarify -----
    req_ids = _REQUIRED_IDS.get((domain, action), ())
    if req_ids:
        missing_ids = [q for q in req_ids if noul(result, q) <= 0.5]
        if missing_ids:
            return RouteDecision(
                route="clarify", missing_fields=missing_ids,
                confidence=domain_conf, domain=domain, action=action, raw=result,
            )

    # 2b) Clause 7.1 / 7.2 - target exactly one explicit login / audit window
    if action in _CLOSURE_TOOL:
        plan = closure_plan(action, user_text)
        if plan.get("needs_login"):
            return RouteDecision(
                route="clarify", missing_fields=["has_user_login_id"],
                confidence=domain_conf, domain=domain, action=action, raw=result,
            )
        if plan.get("needs_window"):
            return RouteDecision(
                route="clarify", missing_fields=["has_audit_window"],
                confidence=domain_conf, domain=domain, action=action, raw=result,
            )

    # 3) Ambiguity -> clarify -------------------------------------------------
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

    # 4) Low domain confidence -> don't guess; route to router skill ---------
    if domain_conf < CONFIDENCE_MIN:
        return RouteDecision(
            route="router", level="super",
            skill_file=_SKILL_FOR["router"],
            confidence=domain_conf, raw=result,
            domain=domain, action=action,
        )

    # 5) Model tier & priority ----------------------------------------------
    level = "super" if (complexity >= COMPLEXITY_SUPER or credential) else "simple"
    priority = "urgent" if (urgency >= URGENCY_URGENT or emotion >= EMOTION_URGENT) else "normal"

    # 6) Approval gate - R-SEC-000: every write needs approval_required=true.
    approval_required = is_write or (action in _APPROVAL_ACTIONS) or (
        is_write and (credential or prior_failure)
    )

    return RouteDecision(
        route=domain,
        level=level,
        priority=priority,
        approval_required=approval_required,
        skill_file=_CLOSURE_SKILL.get(action) or _SKILL_FOR.get(domain),
        confidence=domain_conf,
        domain=domain,
        action=action,
        raw=result,
    )


# Intents that mutate a security record and must therefore respect R-SEC-IMM.
_MUTATING_INTENTS = {
    "user_login",
    "user_login_security",
    "security_group",
    "security_group_permission",
    "security_permission",
    "user_login_security_group",
}

_WRITE_INTENTS = _MUTATING_INTENTS | {"deactivate_login", "audit_archive"}

# Reply fields the verifier requires for each reported intent.
_REQUIRED_REPLY_FIELDS: dict[str, tuple[str, ...]] = {
    "user_login":                ("user_login_id",),
    "user_login_security":       ("user_login_id",),
    "security_group":            ("group_id",),
    "security_group_permission": ("group_id", "permission_id"),
    "security_permission":       ("permission_id",),
    "user_login_security_group": ("user_login_id", "group_id"),
    "deactivate_login":          ("user_login_id",),
    "audit_read":                ("from_date", "thru_date"),
    "audit_archive":             ("from_date", "thru_date"),
}

# Actions that count as a permission change for R-SEC-006 (segregation of
# duties) and as an audit read for the same rule.
_PERMISSION_CHANGE_ACTIONS = {
    "create_security_group_permission",
    "create_security_permission",
    "assign_user_security_group",
    "remove_user_security_group",
    "update_security_group",
}
_AUDIT_READ_ACTIONS = {
    "audit_user_login_history",
    "archive_audit_log",
}

# Password / credential fields that must never appear in a reply payload.
_CREDENTIAL_KEYS = {
    "password",
    "currentpassword",
    "currentpasswordverify",
    "passwordhint",
    "passwordused",
    "password_used",
    "passwordhash",
    "password_hash",
    "sessiondata",
    "session_data",
    "successivefailedlogins",
    "current_password",
    "current_password_verify",
    "password_hint",
}


def _to_dt(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def _enabled(value: Any) -> bool:
    return str(value or "").strip().upper() in ("Y", "YES", "TRUE", "1")


def find_credential_leak(value: Any, path: str = "") -> str | None:
    """Return the dotted path of the first credential field carrying a value.

    R-SEC-000/R-SEC-006 companion: the security agent must never echo
    passwords, password hints or session data - not even hashed.
    """
    if isinstance(value, dict):
        for key, item in value.items():
            key_path = f"{path}.{key}" if path else str(key)
            if str(key).strip().lower() in _CREDENTIAL_KEYS and item not in (None, "", []):
                return key_path
            found = find_credential_leak(item, key_path)
            if found:
                return found
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            found = find_credential_leak(item, f"{path}[{index}]")
            if found:
                return found
    return None


def verify(reply: dict[str, Any]) -> tuple[bool, list[str]]:
    """Cheap structural verifier for a security subagent reply.

    The hard guard-rails (R-SEC-*) live in the tool layer, which owns the
    database row. This verifier checks the shape of the reply so a malformed or
    over-claiming subagent cannot pass silently.
    """
    violations: list[str] = []
    if not isinstance(reply, dict):
        return False, ["reply is not an object"]
    if "intent" not in reply:
        violations.append("missing intent")

    intent = reply.get("intent")
    status = str(reply.get("status", "") or "").upper()

    # Required identifiers for the reported intent.
    for key in _REQUIRED_REPLY_FIELDS.get(intent or "", ()):
        if not reply.get(key):
            violations.append(f"{intent}: {key} is required")

    # R-SEC-000 - all writes require approval_required=true.
    if status == "SUCCESS" and intent in _WRITE_INTENTS:
        if reply.get("approval_required") is not True:
            violations.append(
                f"R-SEC-000: {intent} write did not set approval_required=true"
            )

    # Credential material must never be echoed back.
    leak = find_credential_leak(reply)
    if leak:
        violations.append(
            f"R-SEC-CRED: reply echoes credential material at {leak}"
        )

    # R-SEC-001 - user_login.user_login_id must be unique.
    if intent in ("user_login", "user_login_security"):
        if reply.get("user_login_unique") is False:
            violations.append(
                "R-SEC-001: user_login_id already exists"
            )

    # R-SEC-002 - a login needs a security group before enabled='Y'.
    if intent in ("user_login", "user_login_security"):
        if _enabled(reply.get("enabled")) and reply.get("has_security_group") is False:
            violations.append(
                "R-SEC-002: a login cannot be enabled without a security group"
            )

    # R-SEC-003 - security_group_permission must reference a real permission.
    if intent == "security_group_permission":
        if reply.get("permission_exists") is False:
            violations.append(
                "R-SEC-003: permission is not present in security_permission"
            )

    # R-SEC-004 - deactivation sets enabled='N'; the row is never deleted.
    if intent == "deactivate_login":
        if reply.get("is_disabled") is False:
            violations.append(
                "R-SEC-004: deactivate_login did not set enabled='N'"
            )
        if reply.get("row_deleted") is True:
            violations.append(
                "R-SEC-004: deactivation must not delete the user_login row"
            )

    # R-SEC-005 - user_login_history is append-only.
    if intent in ("audit_read", "audit_archive"):
        if reply.get("history_mutated") is True or reply.get("history_deleted") is True:
            violations.append(
                "R-SEC-005: user_login_history is append-only and must not be "
                "modified or deleted"
            )
        if reply.get("deleted_rows") not in (None, 0, "0"):
            violations.append(
                "R-SEC-005: the audit log must not report deleted rows"
            )

    # R-SEC-006 - SoD: no permission change and audit read in the same turn.
    actions = {
        str(a) for a in (reply.get("actions_this_turn") or []) if a is not None
    }
    if actions & _PERMISSION_CHANGE_ACTIONS and actions & _AUDIT_READ_ACTIONS:
        violations.append(
            "R-SEC-006: a permission change and an audit read must not happen in "
            "the same turn (segregation of duties)"
        )

    # R-SEC-IMM - a disabled login is read-only except via reversal.
    if (
        reply.get("is_disabled") is True
        and status == "SUCCESS"
        and intent in _MUTATING_INTENTS
        and reply.get("is_reversal") is not True
        and reply.get("sod_review_required") is not True
    ):
        violations.append(
            "R-SEC-IMM: a write was reported against a disabled user_login"
        )

    # Clause 7.1 / 7.2 - closure evidence.
    if intent == "deactivate_login" and reply.get("is_disabled") is False:
        violations.append("Clause 7.1: deactivate_login did not disable the login")
    if intent == "audit_archive":
        if reply.get("is_archived") is False:
            violations.append(
                "Clause 7.2: archive_audit_log did not produce a snapshot"
            )
        if reply.get("read_only") is False:
            violations.append(
                "Clause 7.2: archive_audit_log must be read-only"
            )

    return (len(violations) == 0), violations
