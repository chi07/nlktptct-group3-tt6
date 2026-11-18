# nltkvktptct-codetrust — CodeTrust local prototype

This is a local research prototype for a VLP-inspired review of one multi-file Python change. It includes syntax-directed Vietnamese documentation, hierarchical reviewer units, optional LLM-assisted prompt decomposition, embedding-based top-3 retrieval, an LLM trace-link judge, taxonomy-guided mismatch questions, reviewer decisions, and draft assertion checks.

The current UI is plain HTML/CSS/JavaScript served by a Python standard-library API for a dependency-free local spike. It is not yet the planned React frontend or production API service.

## Run locally

From the repository root (the directory containing the top-level Makefile):

```sh
make run
```

Open <http://127.0.0.1:8000> and choose **Tải PR mẫu**. Sessions stay in process memory; restart the server to clear them.

### Optional LLM analysis

The server reads `OPENAI_API_KEY` from the process environment, `codetrust/.env`, or the parent workspace `.env` (in that precedence order). The default chat model is the pinned snapshot `gpt-5.4-2026-03-05`; the default embedding model is `text-embedding-3-small`. Override them with `OPENAI_MODEL` and `OPENAI_EMBEDDING_MODEL`. Never commit an `.env` file.

**Local models (Ollama, LM Studio, any OpenAI-compatible server).** Set `OPENAI_BASE_URL` (default `https://api.openai.com/v1`), e.g. `OPENAI_BASE_URL=http://localhost:11434/v1 OPENAI_MODEL=qwen3.6:latest OPENAI_EMBEDDING_MODEL=nomic-embed-text python3 server.py`. The server needs `/responses` (with `json_schema` output) and `/embeddings`. For loopback hosts the data stays on this machine, `OPENAI_API_KEY` is never sent, the `reasoning` parameter is omitted and the timeout defaults to 900 s (`OPENAI_TIMEOUT`). `GET /api/health` reports the active host, model and whether it is local. `python3 -m benchmark.run --detector llm` then needs no `--allow-external-ai`.

LLM analysis is off unless the reviewer checks the explicit consent box. When enabled, the original prompt and selected Python source are sent from the server to the OpenAI API for prompt-unit decomposition, semantic retrieval, trace-link judging, and mismatch analysis. Use only fictional or otherwise approved data. The API key stays server-side and request bodies are not logged. Leaving consent unchecked runs only the local heuristic path.

## What works in this slice

- Loads a fictional, three-file Python PR or accepts locally selected `.py` files; the user marks which files belong to the AI-generated change and which are context.
- Parses Python syntax with `ast` without importing or executing submitted code.
- Produces syntax-directed behavior statements with source line references.
- Builds intra-snapshot call references. Without consent, trace candidates use lexical overlap only.
- With consent and a configured API key, decomposes the original prompt into exact quoted hierarchical units, retrieves documentation candidates with embeddings (top k=3), applies an LLM link judge, and detects potential mismatches using the paper's taxonomy.
- Highlights untraced requirements/behavior as reviewer questions; saves confirm/edit/reject/unclear decisions in memory.
- Runs CrossHair (bounded symbolic checks) on reviewer-approved assertions and reviewer-written pre/post contracts, in a temp dir with CPU and time limits. This is not a security sandbox.
- Runs a local static API-usage check against a small hand-curated knowledge base (`apikb/python_stdlib.json`).
- Enforces file-count, payload and source-size limits; binds the server to loopback; does not log request bodies.

## Prototype limitations

- This is a partial reproduction: code generation from scratch, the full VLP grammar and LLM-assisted API selection are not implemented. A reviewer-controlled repair loop is available: edited statement / confirmed finding / counterexample → proposal with exact candidate diff → approved child snapshot → revalidation → approved CrossHair checks. The API knowledge base has 10 entries. Repair-model quality has not been evaluated by the S08 browser test, which uses an explicit fake model.
- File, ZIP and read-only local Git base/head ingestion are available, with manifests and source provenance.
- The Vietnamese literate converter is a small AST rule set, not the complete VLP grammar; Python-level API calls are flagged rather than explained using retrieved API documentation.
- CrossHair runs only after the reviewer approves a check; it imports and executes the submitted code. Install `requirements-verifier.txt` into the project SDK (for example `.venv` at the repository root). Without it the checks report `error` and dependent tests are skipped. `no_counterexample_found` is not a proof.
- There is no authentication, durable database, SSO, tenant isolation, production-grade archive upload, or cloud deployment. Use only the fictional sample or non-sensitive code you are authorized to share. Do not expose this server to a public or company network.

The next engineering steps are in `plan.md`; the requirement-to-evidence matrix is in `docs/traceability.md`. This repository contains the prototype; the current project plan and SRS are maintained in the original workspace.

Choose **Tải ví dụ Hình 3** to review the paper-inspired file conflict case. The app submits the buggy fragment for static review. The local test suite checks the in-memory reproduction and its clarified variant with `python3 -m unittest discover -s tests`.

## Repair API and verification

`POST /api/reviews/{id}/repair/propose` accepts exactly one of `statement_id` (edited), `finding_id` (confirmed), or `check_id` (current counterexample), optional `reviewer_note`, and explicit `allow_external_ai: true` when the session has no AI consent. An unlocated finding needs a selected `path` and module-level `function`. The result includes the original/revised function, unified diff, candidate files/hash, evidence fingerprint and model provenance. Model output cannot change signature/decorators, patch context files or add module-level definitions.

`POST .../repair/apply` requires `repair_id`, `approved: true` and `expected_snapshot_sha256`. It applies the previewed candidate once; retry returns the same child. Stale evidence, rejected proposals and in-progress duplicate applies are rejected. Apply never calls CrossHair or a model. `POST .../repair/reject` records an optional reason. `GET /api/reviews/{id}` and JSON export include proposal events, parent/root/children links, round count, source/requirements hashes and verification obligations.

Every child starts with pending validations and no approved checks/results. Reuse `/validation`, `/checks/contract`, `/checks/propose` and `/checks/run`. A contract can carry `goal_id` to formalize a retained assertion goal. Exact old contracts are compared as the same property; a reviewer-formalized replacement is marked `reformulated`, never presented as the original assertion passing. Assertion deletion, predicate changes, ambiguous mapping or changed execution context require formalization. This mapping is conservative and cannot establish semantic equivalence of arbitrary programs.

Run Python/HTTP tests from the root with `make test` and JavaScript syntax with `node --check codetrust/static/app.js`. Optional browser acceptance requires an installed Playwright package and Chrome; it launches a dedicated fixture server (fake model, real CrossHair):

```sh
CODETRUST_PYTHON="$PWD/.venv/bin/python" CODETRUST_PLAYWRIGHT=/path/to/playwright \
  node codetrust/tests/browser_repair.cjs
```

Browser evidence is written to `/tmp/codetrust-s08-browser` by default (`CODETRUST_BROWSER_OUTPUT` overrides it). `browser_server.py` is test-only and is never loaded by the application. No production endpoint returns a reference patch. Real model proposals require the configured provider and per-call consent; failed calls do not create a proposal or modify source.
