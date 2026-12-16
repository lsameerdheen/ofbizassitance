---
skill_id: ofbiz-party.shared.formulas
parent_spec: OFBiz-PARTY-CS-1.0
clauses: [4.6]
role: shared
status: informative
---

# Clause 4.6 — Formula References

> **TODO-REVIEW** — `party_domain.md` states no formulas. The agent performs no
> numeric computation. The only derived values below are structural helpers
> implemented in `tools/ofbiz_tools.py` and never by the language model.

| Identifier | Derived value | Used by |
|-----------|---------------|---------|
| H-1 | `party_class = person` when a person name is supplied, `group` when a group name is supplied (exactly one) | R-PARTY-001 |
| H-2 | `would_create_cycle(from, to)` walks the existing `party_relationship` graph | R-PARTY-003 |
| H-3 | `contact_mech_type = POSTAL_ADDRESS` / `TELECOM_NUMBER` / `EMAIL_ADDRESS`, inferred from the supplied fields | Clause 6.1 |

**4.6.1** A derived value SHALL be recomputed from the stored rows at each call;
results SHALL NOT be cached across turns.

**4.6.2** Party / contact / supplier identifiers reported to the user SHALL come
from the tool reply, never from a model estimate.
