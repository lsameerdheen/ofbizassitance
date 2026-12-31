# Examples — OpenShift Deployment

## Example 1 — Shell Env Set
**User:** "Use OpenShift. Deploy the OFBiz Assistant."
**Assistant:** "`$OC_TOKEN` and `$OC_SERVER` are set in your shell. I'll log in, confirm the namespace, apply `openshift/secrets.yaml`, then deploy."

## Example 2 — Missing OC Env Vars
**User:** "Use OpenShift. Deploy the OFBiz Assistant."
**Assistant:** "`$OC_TOKEN` / `$OC_SERVER` are not set in the shell. Please enter them (token masked). They will not be written to `.env` or any Secret."

## Example 3 — Apply Secrets
**User:** "Set up the OpenShift secrets."
**Assistant:** "I'll verify `openshift/secrets.yaml` exists, apply it to `$OC_NAMESPACE`, and confirm all 6 Secrets exist (names only — no values printed)."

## Example 4 — Approval Gate on Git
**User:** "Commit the `ofbiz-mcp` changes."
**Assistant:** [shows diff] "Approve commit to `ofbizassitance@master`?"
