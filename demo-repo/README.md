# nltkvktptct-demo-repo — BKplus Order Service Demo

A small fictional Python repository for exercising CodeTrust's multi-file review workflow. It is not BKplusSoft or customer code.

## Branches

- `main`: baseline order service before AI-generated validation.
- `ai-generated/positive-total-validation`: sample change based on `PROMPT.md`.

The feature branch contains a deliberate edge-case mismatch: its validation rejects negative totals but accepts zero, despite the prompt requiring strictly positive totals. The other changed files add repository persistence behavior and tests for negative/positive cases, but omit the zero case.

## Inspect the change

```sh
git diff --stat main...ai-generated/positive-total-validation
git diff --name-status main...ai-generated/positive-total-validation
```

For the current CodeTrust local prototype, select the changed Python files from the feature branch and load the prompt from `PROMPT.md`. Git PR/base/head ingestion is not implemented in CodeTrust yet.

## Run tests manually

This repository expects Python 3.11+ and pytest. Tests are included as demo artifacts but have not been run as part of creating this repository.
