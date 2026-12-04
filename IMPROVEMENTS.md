# Improvement leads for which-model

This file tracks potential enhancements, robustness fixes and tooling upgrades.
Items marked `[DONE]` have already been addressed.

## User-visible correctness

- [DONE] **Refresh after OpenCode rewrote the Go docs.** (Fixed: the site V2
  rewrite removed the pricing, estimated-requests, endpoint and privacy tables
  from `go.mdx`, so `refresh` died with `pricing table not found`. Prices,
  allowances, context tiers, peak multipliers and privacy flags now come from
  the public `https://opencode.ai/inference/go/v1/models` list. The per-request
  token profiles OpenCode stopped publishing are carried in
  `data/token-profiles.json`; a model without one shows `-` instead of
  inheriting a sibling's verbosity.)

- [DONE] **Keep the Pareto frontier alive when `coding` is unresolved.** (Fixed:
  Artificial Analysis returned `coding: null` and `agentic: null` for every
  model while still publishing `intelligence`, so the frontier, tiers and the
  budget score column were all dead. They now rank on the best-covered score
  axis (`coding` → `agentic` → `intelligence`) and the budget column is named
  `score` to match.)

- [DONE] **Align the budget view with its legend.** (Fixed: the stale `agentic`
  entry was removed from `BUDGET_LEGEND`; the narrow budget table keeps only the
  `score` column, and `agentic` stays documented in the `perf` view. A test now
  asserts every legend entry maps to a column that is actually rendered.)

- [DONE] **Avoid double JSON serialization in `check --json`.** (Fixed:
  `print_json(data=...)` receives the objects directly; the manual `json.dumps`
  call and its now-unused import are gone.)

- [DONE] **Use a typed kind for `AgentRequest`.** (Fixed: a `RequestKind`
  `StrEnum` with `benchmark` / `pricing` / `identity`; a typo now fails
  validation instead of travelling as a free string.)

- [DONE] **Preserve `as_of` from override files.** (Fixed: `load_overrides`
  returns an `Override` carrying the file's date and citation; a present date is
  kept, otherwise the run date is used.)

- [DONE] **Surface `models.dev` cost disagreements.** (Fixed: `catalog.py` flags
  a model when models.dev's price matches *no* documented tier. models.dev
  collapses tiers into one rate, so matching any single tier counts as
  agreement and tiered models are not spuriously flagged.)

- [DONE] **Guard against `baseline == 0`.** (Fixed: `if baseline is not None:`
  everywhere, and `verbosity_index` returns `None` for a non-positive baseline
  instead of dividing by zero.)

- [DONE] **Count `not_found` honestly in the provenance panel.** (Fixed: it
  claimed `benchmarks resolved: 33/33` while counting investigated-but-empty
  records as resolved; it now reports scored, searched-none and pending
  separately.)

## Benchmark data integrity

- [DONE] **Audit the curated overrides against Artificial Analysis.** (Fixed: 24
  of the 28 committed overrides were wrong or actively harmful and were removed.)

  - `coding` was right 15/15, but `agentic` was wrong 9/9 (always 5–14 points
    too high) and `intelligence` was wrong 11/16 — two of them confirmed on the
    very AA pages the overrides cited (GPT-5.6 Luna 51 vs **37**, GLM-5.1 32 vs
    **26**).
  - 8 of the 12 `not_found` answers were false: AA does score those models. Only
    Hy4 preview, MiMo-V2.6-Flash and Space Bunny Free are genuinely absent.
    Qwen3.8 Flash was left as `not_found` (ambiguous against AA's
    `Qwen3.8-Flash-Next`).
  - Root cause: AA slugs use dashes (`glm-5-3-flash`) where the docs keep the
    dot (`glm-5.3-flash`), so the matcher silently missed 10 models AA already
    covered, and those models were sent to the agent instead.
  - Fix: fold dots to dashes when matching AA slugs, add four explicit aliases,
    delete the bad overrides. Scored models went 21 → 29, `not_found` 12 → 4.

- [DONE] **Verify overrides against AA.** (Added `which-model verify`: it flags a
  scored key that contradicts AA, or a `not_found` for a model AA scores, and
  exits non-zero. The agent work list now tells agents to run it.)

## Robustness and performance

- [DONE] **Reject `--offline --force` in `report`.** (Fixed: the combination is
  now reported as an error.)

- [DONE] **Narrow exception handling in the Artificial Analysis fetch.** (Fixed:
  catch `httpx.HTTPError` and `json.JSONDecodeError` instead of `Exception`.)

- [DONE] **Treat corrupted cache metadata as a cache miss.** (Fixed:
  `_read_cache` now returns `None` on invalid JSON, missing keys or malformed
  dates.)

- [ ] **Add HTTP retries.** `fetch.py` makes a single `httpx.get` call per URL.
  A transient failure currently falls back to stale cache or crashes. Add retries
  via an `httpx` transport or `tenacity`.

- [ ] **Fetch sources in parallel.** The Go catalog, `models.dev` and `zen`
  endpoints are fetched sequentially (`pipeline.py`). Use `httpx.AsyncClient` to run them
  concurrently.

- [ ] **Support conditional HTTP requests.** The cache only uses TTL. Add
  `If-None-Match` / `If-Modified-Since` to avoid re-downloading unchanged
  upstream files.

- [ ] **Give friendlier network-error messages.** A connection failure currently
  surfaces as a Python traceback. Wrap fetch errors in a short actionable
  message.

## Tooling and maintainability

- [ ] **Add static type checking.** Install and configure `mypy` (or `pyright`)
  in the dev dependency group and enforce it in CI.

- [ ] **Add continuous integration.** Create a GitHub Actions workflow that runs
  `uv sync`, `ruff check .`, `pytest` and the type checker on every push and PR.

- [ ] **Measure test coverage.** Add `pytest-cov` and a `make coverage` target.
  Aim for a high bar on the math and reconciliation modules.

- [ ] **Remove dead code.** `fetch.py` defines a public `sleep()` helper that is
  never used. Delete it or expose it intentionally.

- [ ] **Configure a pre-commit hook.** Optional but helpful to keep `ruff` and
  `mypy` green before commits.

## Features and UX

- [ ] **Support machine-readable report outputs.** Add `--format json` and/or
  `--format csv` to `which-model report` for scripting and spreadsheet import.

- [ ] **Add snapshot diff.** `data/snapshot/YYYY-MM-DD/` already exists. Add a
  `which-model diff <date>` command to compare prices/scores between two refresh
  dates.

- [ ] **Make the data directory configurable.** The CLI always uses the current
  working directory (`Path.cwd()`). Support `--data-dir` or a
  `WHICH_MODEL_DATA_DIR` environment variable.

- [ ] **Account for cache-write tokens.** `TaskProfile` only carries input,
  cached and output tokens. If the docs ever publish cache-write token counts,
  include `cache_write_usd` in `cost_per_request`.

- [ ] **Expose provenance disagreements more prominently.** Models served but
  unlisted, or listed but not served, are reported in the provenance view.
  Consider a non-zero exit code for `check` when structural mismatches exist.

- [ ] **Trend dashboards.** Plot cost-per-task or coding-score evolution over
  time using the daily snapshots.

## Refactoring ideas

- [ ] **Extract HTTP client configuration.** Move user-agent, timeouts and retry
  policy into a single place instead of hard-coding them in `Fetcher`.

- [ ] **Unify slug utilities.** `catalog.slugify()` and `agent.slug()` behave
  slightly differently. Consolidate on one slug function to avoid surprises in
  override filenames.

- [ ] **Model the pricing-window logic more explicitly.** `LIMIT_WINDOWS` is a
  module-level dict. A small dataclass or enum would make the 5h/week/month
  semantics clearer.

## How to use this list

Pick items from the top of each section first — they are the highest-value,
lowest-risk wins. Before starting a larger feature (parallel fetch, diff command,
trend dashboard), open a short design note so the trade-offs stay visible.
