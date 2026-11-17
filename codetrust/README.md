# nltkvktptct-codetrust — CodeTrust local prototype

This is a local research prototype for a VLP-inspired review of one multi-file Python change. It includes syntax-directed Vietnamese documentation, hierarchical reviewer units, optional LLM-assisted prompt decomposition, embedding-based top-3 retrieval, an LLM trace-link judge, taxonomy-guided mismatch questions, reviewer decisions, and draft assertion checks.

The current UI is plain HTML/CSS/JavaScript served by a Python standard-library API for a dependency-free local spike. It is not yet the planned React frontend or production API service.

## Run locally

From the repository root:

```sh
python3 server.py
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

- This is only a partial reproduction: it does not implement code generation or repair loops, the full VLP grammar, or LLM-assisted API selection. The API knowledge base has 10 entries. CrossHair properties are written by the reviewer, not derived automatically. LLM findings are suggestions requiring human validation. No LLM result has been measured yet.
- The user supplies the changed-file snapshot; Git base/head diff ingestion is not implemented yet.
- The Vietnamese literate converter is a small AST rule set, not the complete VLP grammar; Python-level API calls are flagged rather than explained using retrieved API documentation.
- CrossHair runs only after the reviewer approves a check; it imports and executes the submitted code. Install it with `python3 -m venv .venv && .venv/bin/pip install crosshair-tool==0.0.113` in `codetrust/`; without it the checks report `unknown` and CrossHair tests are skipped. `no_counterexample_found` is not a proof.
- There is no authentication, durable database, SSO, tenant isolation, production-grade archive upload, or cloud deployment. Use only the fictional sample or non-sensitive code you are authorized to share. Do not expose this server to a public or company network.

The next engineering steps are in `plan.md`; the requirement-to-evidence matrix is in `docs/traceability.md`. This repository contains the prototype; the current project plan and SRS are maintained in the original workspace.

Choose **Tải ví dụ Hình 3** to review the paper-inspired file conflict case. The app submits the buggy fragment for static review. The local test suite checks the in-memory reproduction and its clarified variant with `python3 -m unittest discover -s tests`.
