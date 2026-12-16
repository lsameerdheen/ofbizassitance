---
skill_id: ofbiz-marketing.shared.formulas
parent_spec: OFBiz-MARKETING-CS-1.0
clauses: [3]
role: shared
status: todo-review
---

# Clause 3 — Formulas

> **TODO-REVIEW** — `marketing_domain.md` states **no** formulas, scores,
> forecasts or tolerances. The agent performs **no** arithmetic business
> computation. Response rates, revenue forecasts and opportunity probabilities
> are stored as supplied; the agent never derives or estimates them.

## 3.1 — Structural values computed by the tool layer

These are deterministic shape checks, not business formulas.

### H-1 — Campaign status

```
status = upper(marketing_campaign.status_id) if known else "MKTG_PLANNED"
terminal = status in MKTG_TERMINAL_STATUSES   (default MKTG_COMPLETED, MKTG_CANCELLED)
archived = terminal and is_active == "N"
```

### H-2 — Date-window test (R-MKTG-001 / R-MKTG-004)

```
valid_window(from_date, thru_date) =
    from_date is None or thru_date is None or from_date < thru_date
```

### H-3 — Consent evidence (R-MKTG-005)

```
consented(party, list) =
    any(contact_list_party_status.status_id in CONSENT_STATUSES for the pair)
    or any(subscription_comm_event exists for a subscription of party)
```

`CONSENT_STATUSES` defaults to `CLP_ACCEPTED,CLP_VERIFIED` (`TODO-REVIEW`).

### H-4 — Tracking-code uniqueness (R-MKTG-004)

```
unique(campaign, group, subgroup) =
    no other tracking_code with the same (marketing_campaign_id, group_id, subgroup_id)
```

## 3.2 — Prohibited computations

- No response-rate, ROI, budget-variance or forecast arithmetic.
- No probability inference for a sales opportunity: use the supplied
  `estimated_probability` or the stage's `default_probability`.
- No inferred discount or price from a campaign price / promo attachment; that
  belongs to the product agent.
