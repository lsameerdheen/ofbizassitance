# OFBiz Human Resources Generation Report

## 1. Scope

Generated `agents/humanres/` from `docdev/humanres_domain.md`, mirroring the
completed `agents/marketing/` and `agents/content/` domains. No file under
`agents/orders/` or `agents/purchaseorder/` was modified.

Delivered:

- runtime: `config.py`, `server.py`, `agent.py`, `agentworkflow.py`,
  `systemonedecition.py`, `memorycompress.py`, `humanresskills.py`
- subagents: `_common.py`, `_factory.py`, `employment_agent.py`,
  `performance_agent.py`, `leave_agent.py`
- tools: `tools/ofbiz_tools.py` with `EMPLOYMENT_TOOLS` (9),
  `PERFORMANCE_TOOLS` (10), `LEAVE_TOOLS` (11), `CLOSURE_TOOLS` (2)
- skills: `SKILL.md`, `MANIFEST.yaml`, `README.md`, `_shared/00..05`,
  `05-employment/`, `06-performance/`, `07-leave/`, `08-closure/`,
  `assets/humanres-domain.md`
- packaging: `.env.example`, `Dockerfile_humanres`, this README
- frontend: `humanres` domain entry + 4 quick prompts
- tests: `skills/testing/ofbiz-humanres/`

## 2. Phase A approvals

Phase A produced a reconciliation note; the user approved it and **all
substitutions H-1 … H-10** before Phase B. Key substitutions:

| # | Document assumption | Delivered behaviour |
|---|---------------------|---------------------|
| H-1 | `createSalaryStepNew` | `createSalaryStep` |
| H-2 | `createPersonTraining` | `assignTraining` (+ `applyTraining`) |
| H-3 | termination service/table | `updateEmployment(terminationTypeId, terminationReasonId, thruDate)` |
| H-4 | payroll-period table / close service | `expirePayHistory` over open `pay_history` rows + totals |
| H-5 | `archive_hr_record` service | set `thru_date` via the record's own service; employment → termination |
| H-6 | score range check | catalogue-only validation (`perf_review_item_type`, `perf_rating_type`) |
| H-7 | leave hours on `empl_leave` | `getPartyLeaveHoursForDate`; compare only when hours supplied |
| H-8 | employment status column | terminated = `through_date` or `termination_type_id` |
| H-9 | only `createTerminationReason` | add `createTerminationType` |
| H-10 | leave approval via `updateEmplLeave` | `updateEmplLeaveStatus` alongside it |

## 3. Routing and approval policy

- Routes: `employment`, `performance`, `leave`, `router`.
- `_SKILL_FOR`: employment → `05.1-employment-create.md`, performance →
  `06.1-perf-review.md`, leave → `07.1-leave-request.md`, router → `SKILL.md`.
- `_CLOSURE_SKILL`: `close_payroll_period` → `08.1-payroll-close.md`,
  `archive_hr_record` → `08.2-hr-archive.md`.
- `_APPROVAL_ACTIONS` (8): `create_employment`, `create_pay_history`,
  `create_perf_review`, `create_person_training`, `create_empl_leave`,
  `terminate_employment`, `close_payroll_period`, `archive_hr_record`, plus every
  write via R-HR-000.
- `interrupt_on` (3): `create_pay_history`, `terminate_employment`,
  `close_payroll_period`.
- `_CLOSURE_ACTIONS`: `close_payroll_period`, `archive_hr_record`; handled
  deterministically by the orchestrator via `closure_plan()` (needs period /
  needs record / needs confirmation / execute).

## 4. Compliance controls

- **PII / HR-data sensitivity** — `_redact()` + `_PII_KEYS` strip identity,
  contact and bank fields from every returned row; the memory digest carries only
  opaque party / employment / pay-grade / review / training / leave IDs.
- **Termination / payroll confirmation** — both are `interrupt_on` terminal
  actions; termination also requires a catalogued type *and* reason (R-HR-005).
- **Segregation of duties** — performance review vs approval, and leave request
  vs approval, should use different parties; `create_perf_review` surfaces
  `sod_review_required` when employee and manager are the same party.

## 5. Validation performed

- `py -3 -m py_compile` on every runtime, subagent, tool and test `.py` file:
  clean (exit 0).
- No live stack was started and no test suite was executed for this pass; per
  instruction the only validation is syntax checking plus the offline suite that
  ships with the domain.

## 6. Known gaps / follow-ups

- All `R-HR-001` … `R-HR-005` semantics are `TODO-REVIEW` and need domain-expert
  sign-off. Default catalogues (`LEAVE_REQUESTED`, `TRAINING_REQUESTED`,
  `INTERNAL_ORGANIZATIO`) are placeholders.
- `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx` is a thin registry stub; the
  existing `src/__tests__/config.test.js` imports helpers the stub does not
  export (pre-existing gap for every domain). The humanres assertions were added
  consistently with the other domains.
- `agents/humanres/tools/ofbiz_tools.py` defaults `MCP_BASE_URL` to
  `http://localhost:8000`; set it explicitly for end-to-end runs (the frontend
  talks to `:8097`, the agent to `/mcp/humanres` on `:8000`).
