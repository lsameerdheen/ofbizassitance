# Multi-Value Input Form Popup Spec

## Purpose
Collect multiple missing attributes for an OFBiz operation without cluttering chat.

## Trigger Rules
- Open popup only when `form_spec.fields.length >= 2` (multi-value) or when running a parameterized saved template.
- Single missing value uses inline input (`SingleValueInline`) in chat.
- Never open a popup for a normal business answer/confirmation.

## Form Spec
```json
{
  "title": "Create Reference Data - Unit of Measure",
  "messagePrefix": "Done. Here are the requested values:",
  "submitLabel": "Submit and say done",
  "fields": [
    {"name":"uomId","label":"Unit of Measure ID (uomId)","required":true,"type":"text"},
    {"name":"description","label":"Description","required":false,"type":"text"}
  ]
}
```

## Submission
- User fills fields and clicks submit.
- Frontend builds plain-English answer: `Done. Here are the requested values: Unit of Measure ID (uomId)=BOX, Description=Shipping carton.`
- Answer is sent as a normal chat message through assistant `/chat`.
- Assistant continues the same workflow; no raw form payload shown in chat.

## Validation/Accessibility
- Required fields block submit with inline error.
- Labels bound to inputs; select options supported.
- Escape closes; dialog has accessible name.