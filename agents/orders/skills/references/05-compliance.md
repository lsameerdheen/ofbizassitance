---
skill_id: ofbiz-order-o2c.shared.compliance
parent_spec: OFBiz-ORD-O2C-CS-1.0
clauses: [11]
role: shared
status: normative
---

# Clause 11 — Compliance

**11.1** An implementation claiming conformity to this specification SHALL:

- (a) enforce all constraints in §4.4 (business rules);
- (b) reject any state transition not shown in §4.2 or §4.3;
- (c) provide evidence artifacts as listed in each clause's Evidence
  sub-clause;
- (d) execute every state-changing skill transactionally (**[TX]**).

**11.2** Non-conformance SHALL be reported against the failing clause number
(e.g. `"Clause 7.5.5 — completion constraint violated"`).