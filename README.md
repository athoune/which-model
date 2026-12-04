# which-model

Terminal dashboard comparing **OpenCode Go** models on the two axes that
actually matter when you pay a flat $10/month:

- **real budget cost** — how much of a model's monthly allowance one coding
  task consumes, and how many tasks that buys, *including per-model verbosity*;
- **coding performance** — benchmark scores for agentic coding work.

Prices, allowances and capabilities are fetched over HTTP and computed
locally. **No LLM is called at runtime**, so you can refresh as often as you
like at zero cost.

```
uv sync
uv run which-model refresh    # fetch + normalise (network, no LLM)
uv run which-model report     # render the dashboard
```

```
╭──────────────────────────────── which-model · OpenCode Go ─────────────────────────────────╮
│ 31 models  ·  19 with benchmark scores  ·  2 searched, no citable source  ·  29 awaiting   │
│ an agent  ·  verbosity baseline 292 output tokens                                          │
╰────────────────────────────────────────────────────────────────────────────────────────────╯
                    Budget: what one task costs inside the Go allowance
Model                       Allow          $/M  Verb  ¢/task      5h      /mo  score  src
  Muse Spark 1.2 Contribu…     60      0.1/0.2   103   0.03¢  45,317  226,586      -  —
★ Muse Spark 1.3 Contribu…     60      0.1/0.2   103   0.03¢  45,317  226,586   37.0  aa
  DeepSeek V4.1 Flash 1017    100     0.15/0.6   106   0.05¢  43,346  216,732   32.0  aa
  MiMo-V2.6-Flash              60    0.14/0.28   101   0.04¢  30,075  150,376   27.0  mixed
  GLM-5.3-Flash                60     0.15/0.5    68   0.19¢   6,316   31,579   28.0  aa
  Qwen3.8 Flash                30    0.15/0.47    68   0.11¢   5,396   26,978      -  n/a
  Qwen3.7 Plus                 60      0.4/1.6    65   0.28¢   4,310   21,552      -  —
  Hy3                          60    0.14/0.58   101   0.28¢   4,301   21,507      -  —
  GPT-6 Luna                   15      0.1/0.5    75   0.07¢   4,225   21,127   28.0  aa
  MiniMax M3.1 Flash           20     0.15/0.6   123   0.10¢   3,876   19,380   29.0  aa
  Claude Haiku 5.5             15      0.1/0.5    82   0.08¢   3,846   19,231   37.0  aa
  MiMo-V2.6-Pro                15   0.435/0.87   104   0.09¢   3,258   16,291   30.0  aa
  MiniMax-M3                   60      0.3/1.2    65   0.37¢   3,208   16,038   19.0  aa
  Hy4                          60  0.834/2.501   101   0.44¢   2,707   13,535      -  —
  GLM-5.3                     200      1.4/4.4    51   1.52¢   2,639   13,193   32.0  aa
  GPT-5.6 Luna                 15      0.2/1.2    75   0.15¢   2,049   10,246   24.0  aa
  Hy4 preview                  30  0.834/2.501   101   0.44¢   1,353    6,767      -  n/a
  DeepSeek V4 Pro              15    0.66/1.98    99   0.29¢   1,044    5,221   23.0  aa
★ Kimi K3.1 Pro                60         2/10   103   2.04¢     588    2,941   47.0  aa
  Grok 4.7                     15          2/6    41   1.77¢     169      845   35.0  aa
  Qwen3.8 Max                  15          2/6    68   1.85¢     162      809   34.0  aa
  Kimi K3                      15         3/15   103   3.06¢      98      490      -  —
  Iceman Contributor Free   unlim          0/0     -       -       ∞        ∞      -  —
  Gemini 4 Argon               15         4/20     -       -       -        -   51.0  aa
  Qwen4 Max                    15      1.5/4.5     -       -       -        -   43.0  aa
  LongCat-2.5                  60      0.3/1.2     -       -       -        -      -  —
  Step 5                       15        1/2.7     -       -       -        -   40.0  aa
  Hy4 flash                   100   0.07/0.281     -       -       -        -      -  —
  Beam Contributor          unlim          0/0     -       -       ∞        ∞      -  —
  GLM-5.4                      15      1.4/4.4     -       -       -        -   42.0  aa
  MiniMax M4                   15      0.8/3.1     -       -       -        -      -  —
╭────────────────────────────────────────── Legend ──────────────────────────────────────────╮
│ ★  Pareto frontier: no other model is both cheaper AND better scored                       │
│                                                                                            │
│ Model   model name; a ★ prefix marks the Pareto frontier (see above)                       │
│ Allow   monthly included usage for that model, in dollars, or unlimited                    │
│ $/M     token price per million tokens, input / output                                     │
│ Verb    verbosity index: 100 = median output length across models                          │
│ ¢/task  cost of ONE task, counted in allowance cents — not money you pay                   │
│ 5h      tasks that fit in the 5-hour window (20% of the allowance)                         │
│ /mo     tasks that fit in the monthly window (100% of the allowance)                       │
│ score   benchmark score, 0-100: coding when available, otherwise general intelligence. '-' │
│ = not resolved                                                                             │
│ src     where the score comes from: see the source legend below                            │
│                                                                                            │
│ source: aa = Artificial Analysis · seed = curated seed · override = human/agent · n/a =    │
│ searched, nothing citable · mixed = several of these                                       │
│ verbosity baseline: 100 on the index = 292 output tokens per task                          │
╰────────────────────────────────────────────────────────────────────────────────────────────╯
```

## Views

```bash
uv run which-model report --view budget       # ¢/task, tasks per 5h and per month
uv run which-model report --view verbosity    # output length and its cost impact
uv run which-model report --view perf         # performance tiers, Pareto frontier
uv run which-model report --view provenance   # sources, disagreements, gaps
```

Pareto stars and tiers follow the best-covered score axis: `coding` when
Artificial Analysis publishes it, otherwise `agentic`, then general
`intelligence`. This keeps the frontier visible when a coding index is still
unresolved instead of silently marking no model.

Handy flags: `--offline` (never touch the network), `--force` (ignore the
cache TTL), `--width N` (force output width).

## Why "price" needed a correction

Under OpenCode Go you do **not** pay per token. The published per-token
prices only decrement a per-model **monthly allowance** ($15 to $200, or
unlimited). The metric that matters is therefore:

```
cost_per_task   = (in·price_in + cached·price_cache_read + out·price_out) / 1e6
tasks_per_month = monthly_limit / cost_per_task
tasks_5h        = 0.20 × tasks_per_month      # 5h is usually the binding window
```

The formula is the one OpenCode used for its former *estimated requests*
table: before that table was removed, 27 of 31 published rows reproduced
within 0.5 %. The four exceptions were the page contradicting itself, not a
formula error.

## Verbosity: measured, not guessed

Each model's per-request token counts come from `data/token-profiles.json`,
the last values OpenCode published before it dropped the estimated-requests
table. A model with no published profile shows `-` in the budget columns;
no profile is inferred from a sibling model. The `output` count is the
verbosity signal. The dashboard normalises it into an
index (100 = median output length) and shows a **sensitivity bar**: the cost
if that model were twice as chatty.

A caveat the dashboard makes visible rather than hides: under Go's token
profile, output length is often **not** the dominant cost — cached context
reads are. The `share of cost` bar in the verbosity view shows the split per
model, so "verbose" and "expensive" are never conflated.

## Data sources

| Data | Source | Notes |
| --- | --- | --- |
| Prices, allowances, context tiers | `https://opencode.ai/inference/go/v1/models` | public, no key; peak/off-peak multipliers included |
| Per-request token profiles | `data/token-profiles.json` | last values OpenCode published; nothing is inferred |
| Capabilities, context, modalities | `models.dev/api.json` | **zero benchmark data** in the whole DB |
| What is actually served | `https://opencode.ai/zen/go/v1/models` | no prices; disagreements are reported |
| Coding scores | Artificial Analysis (optional) + curated seed | never inferred |

Raw responses are cached under `data/cache/` with a 12 h TTL. If the network
is down, the last cache is used and a warning is printed — a stale dashboard
beats no dashboard.

## Handing work to an agent

When something cannot be resolved deterministically, `refresh` writes:

- **`data/agent-requests/README.md`** — the master instruction file. It is
  self-contained: mission, exact output JSON shape, hard rules, the full work
  list with verbatim model names and target paths, and how to verify. This is
  the file to hand to an agent;
- `data/agent-requests/<slug>.md` — one file per model with its specifics
  (missing keys, where to look, target path).

`check` exits non-zero and points at the master file:

```bash
uv run which-model check          # exit 1 and list the gaps
uv run which-model check --json   # machine-readable
```

After overrides are written, `verify` cross-checks them against Artificial
Analysis, because overrides outrank AA and a wrong one hides the right value:

```bash
uv run which-model verify         # exit 1 on any override that contradicts AA
```

A human or an agent answers by writing `data/overrides/<slug>.json`:

```json
{
  "model_name": "GLM-5.3",
  "scores": { "coding": 61.2, "agentic": 48.0 },
  "source": "https://.../swebench-verified",
  "as_of": "2026-09-25"
}
```

Requests are **per score key**: a model Artificial Analysis covers only for
`intelligence` is still requested for `coding` and `agentic`.

If a real search finds nothing citable, the agent writes an empty answer
instead of a guess:

```json
{ "model_name": "GLM-5.3", "scores": {}, "status": "not_found",
  "source": "<what was checked>", "as_of": "2026-09-25" }
```

The model then shows `n/a` and is not requested again. Overrides always win.
Only citable values belong there: **an absent score is honest, an invented one
is worse than useless**. Matching is deliberately strict — an alias
(`data/aliases.json`), an exact id, or an unambiguous creator-prefixed slug.
There is no fuzzy matching, so `GLM-5.3` can never inherit `GLM-5.3-Flash`
scores. Slugs are compared with dots and dashes folded together, because AA
writes `glm-5-3-flash` where the model list writes `glm-5.3-flash`; without that,
every dotted model would be missed and re-requested needlessly.

## Artificial Analysis

Set `AA_API_KEY` to pull coding/agentic scores automatically. The free tier
(100 req/day) is enough. Without a key, scores come from
`data/benchmarks.seed.json` and overrides only, and the queue reports the gap.

## Configuration files

- `data/benchmarks.seed.json` — curated fallback scores, safe to commit;
- `data/aliases.json` — map a Go model name to an Artificial Analysis slug;
- `data/overrides/` — curated answers, one file per model, safe to commit.

## Development

```bash
uv run pytest
```
