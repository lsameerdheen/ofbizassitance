---
skill_id: ofbiz-product.shared.formulas
parent_spec: OFBiz-PRODUCT-CS-1.0
clauses: [4.7]
role: shared
status: informative
---

# Clause 4.7 — Formula References

> **TODO-REVIEW** — `product_domain.md` states no formulas. The agent performs no
> pricing computation, discount calculation or cost roll-up. The only derived
> values below are structural helpers implemented in `tools/ofbiz_tools.py` and
> `systemonedecition.py`, never by the language model.

| Identifier | Derived value | Used by |
|-----------|---------------|---------|
| H-1 | `status = PROD_ARCHIVED` if `ARCHIVED=Y`; else `PROD_DISCONTINUED` if `DISCONTINUED=Y`; else `PRODUCT_STATUS` if known; else `PROD_ENABLED` | R-PROD-IMM, Clauses 8.1 / 8.2 |
| H-2 | `change_ratio = (new - previous) / previous` (or `abs(new) > 0` when `previous == 0`); a ratio above `PROD_PRICE_TOLERANCE` is a variance breach | A-3 |
| H-3 | `window_valid = from_date < thru_date` when both are set; a missing bound is unconstrained | R-PROD-003 |
| H-4 | `price_ok = price >= 0` for `PURCHASE` / `AVERAGE_COST` price types | R-PROD-002 |

**4.7.1** A derived value SHALL be recomputed from the stored rows at each call;
results SHALL NOT be cached across turns.

**4.7.2** Product / price / supplier identifiers reported to the user SHALL come
from the tool reply, never from a model estimate.

**4.7.3** The agent SHALL NOT compute a selling price, margin, tax or promotion
discount. It records the values the requester supplies and the services return.
