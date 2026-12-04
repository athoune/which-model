"""The public Go model catalog.

Until November 2026 the Go page published its prices, monthly allowances and
estimated requests as markdown tables in ``go.mdx``. The site V2 rewrite
dropped those tables in favour of a link to this endpoint, which is now the
only machine-readable description of the Go offer.

``GET https://opencode.ai/inference/go/v1/models`` needs no API key. Each
item is a models.dev v2 entry (limits, capabilities, modalities, per-token
prices with context-tier overrides and time multipliers) plus a ``go`` block
with the monthly usage limit per plan and the training / retention flags.
"""

from __future__ import annotations

import json

from ..schemas import GoCatalog, GoModel, Limit, Period, PricingRow, Qualifier, QualifierKind

URL = "https://opencode.ai/inference/go/v1/models"

# The dashboard models the $10/month individual plan only.
PLAN = "go"

# Protocol key -> path appended to the base URL, so the stored endpoint is
# the URL a client actually calls.
_PROTOCOL_PATHS = {
    "chat-completions": "/chat/completions",
    "responses": "/responses",
    "messages": "/messages",
    "embeddings": "/embeddings",
}


def parse(payload: dict, *, source_url: str = URL, source_ref: str | None = None) -> GoCatalog:
    models = [_parse_model(item) for item in payload.get("data", []) if _is_chat(item)]
    if not models:
        # An empty answer is a shape change or an auth wall, never a real offer:
        # failing loudly beats writing a dashboard with no models.
        raise ValueError("no chat models in the Go catalog payload")
    return GoCatalog(source_url=source_url, source_ref=source_ref, models=models)


def load(text: str, *, source_url: str = URL, source_ref: str | None = None) -> GoCatalog:
    return parse(json.loads(text), source_url=source_url, source_ref=source_ref)


def _is_chat(item: dict) -> bool:
    """Decision and embedding models are served by Go but are not coding models.

    Comparing them on tokens per coding task would be meaningless, and they
    have no token profile, so they stay out of the catalog.
    """
    return item.get("type") == "chat"


def _parse_model(item: dict) -> GoModel:
    text_cost = (item.get("cost") or {}).get("text") or {}
    input_block = text_cost.get("input") or {}
    output_block = text_cost.get("output") or {}
    name = item.get("name") or item["id"]
    allowance, unlimited, free = _allowance(item, input_block, output_block)
    go = item.get("go") or {}

    return GoModel(
        name=name,
        model_id=item.get("id"),
        endpoint=_endpoint(item),
        rows=_rows(
            name,
            item,
            input_block,
            output_block,
            allowance=allowance,
            unlimited=unlimited,
            free=free,
        ),
        listed=True,
        privacy_training="Used" if go.get("training") else "Not used",
        privacy_retention="0 days" if go.get("zdr") else None,
    )


def _allowance(
    item: dict, input_block: dict, output_block: dict
) -> tuple[float | None, bool, bool]:
    """Return ``(monthly_usd, unlimited, free)`` for the individual plan.

    The API expresses a free model as a zero price with no monthly usage:
    that combination means "no allowance to spend", i.e. unlimited use. A
    paid model with no published usage is *not* unlimited; its limit is
    simply unknown.
    """
    free = _is_free(input_block, output_block)
    usage = ((item.get("go") or {}).get("monthly_usage") or {}).get(PLAN)
    if usage is None:
        return None, free, free
    return float(usage), False, free


def _is_free(input_block: dict, output_block: dict) -> bool:
    """A model is free when both token prices are explicitly zero."""
    return input_block.get("price") == 0 and output_block.get("price") == 0


def _rows(
    name: str,
    item: dict,
    input_block: dict,
    output_block: dict,
    *,
    allowance: float | None,
    unlimited: bool,
    free: bool,
) -> list[PricingRow]:
    limit = Limit(amount_usd=allowance, unlimited=unlimited)
    base = _row(name, input_block, output_block, Qualifier(), limit=limit, free=free)
    rows = [base]

    rows.extend(
        _tier_row(name, threshold, input_block, output_block, input_override, output_override, limit, free)
        for threshold, input_override, output_override in _context_tiers(input_block, output_block)
    )

    factor = _peak_factor(item)
    if factor is not None:
        # The published price is the off-peak rate; named windows multiply it.
        base.qualifier = Qualifier(
            raw="Off-Peak", kind=QualifierKind.PERIOD, period=Period.OFF_PEAK
        )
        rows.append(_scaled_row(base, factor))
    return rows


def _row(
    name: str,
    input_block: dict,
    output_block: dict,
    qualifier: Qualifier,
    *,
    limit: Limit,
    free: bool,
) -> PricingRow:
    cache = input_block.get("cache") or {}
    return PricingRow(
        raw_name=name,
        name=name,
        qualifier=qualifier,
        input_usd=input_block.get("price"),
        output_usd=output_block.get("price"),
        cache_read_usd=cache.get("read"),
        cache_write_usd=_cache_write(cache.get("write")),
        free=free,
        limit=limit.model_copy(),
    )


def _cache_write(value: object) -> float | None:
    """Collapse the TTL-keyed cache-write prices to the cheapest one.

    The API prices cache writes per time-to-live (``{"30m": 0.125, "12h":
    0.25}``). A single figure is kept for display; the cost formula ignores
    cache writes because the published task profiles never write cache.
    """
    if isinstance(value, dict):
        prices = [price for price in value.values() if isinstance(price, (int, float))]
        return min(prices) if prices else None
    return value if isinstance(value, (int, float)) else None


def _overrides(block: dict) -> dict[int, dict]:
    overrides: dict[int, dict] = {}
    for override in block.get("overrides") or []:
        threshold = ((override.get("when") or {}).get("context") or {}).get("gt")
        if isinstance(threshold, int):
            overrides[threshold] = override
    return overrides


def _context_tiers(
    input_block: dict, output_block: dict
) -> list[tuple[int, dict, dict]]:
    """Pair input and output overrides by their shared context threshold."""
    input_overrides = _overrides(input_block)
    output_overrides = _overrides(output_block)
    tiers = []
    for threshold in sorted(set(input_overrides) | set(output_overrides)):
        tiers.append(
            (
                threshold,
                input_overrides.get(threshold, input_block),
                output_overrides.get(threshold, output_block),
            )
        )
    return tiers


def _tier_row(
    name: str,
    threshold: int,
    input_block: dict,
    output_block: dict,
    input_override: dict,
    output_override: dict,
    limit: Limit,
    free: bool,
) -> PricingRow:
    qualifier = Qualifier(
        raw=f"> {threshold // 1000}K tokens",
        kind=QualifierKind.CONTEXT,
        context_threshold=threshold,
        context_above=True,
    )
    return _row(
        name,
        _merge_input(input_block, input_override),
        output_override,
        qualifier,
        limit=limit,
        free=free,
    )


def _merge_input(input_block: dict, override: dict) -> dict:
    """Overlay an input override, keeping any cache rate it does not restate."""
    merged = {**input_block, **override}
    override_cache = override.get("cache")
    if override_cache is not None:
        merged["cache"] = {**(input_block.get("cache") or {}), **override_cache}
    return merged


def _peak_factor(item: dict) -> float | None:
    """The largest price multiplier, or ``None`` when there is no peak rate."""
    multipliers = (item.get("cost") or {}).get("multipliers") or []
    factors = [
        float(entry["factor"])
        for entry in multipliers
        if isinstance(entry.get("factor"), (int, float)) and entry["factor"] != 1
    ]
    return max(factors) if factors else None


def _scaled_row(base: PricingRow, factor: float) -> PricingRow:
    """A copy of ``base`` at the multiplied (peak) price."""
    peak = base.model_copy(deep=True)
    peak.qualifier = Qualifier(
        raw=f"Peak (x{factor:g})", kind=QualifierKind.PERIOD, period=Period.PEAK
    )
    for attribute in ("input_usd", "output_usd", "cache_read_usd", "cache_write_usd"):
        value = getattr(peak, attribute)
        if value is not None:
            setattr(peak, attribute, value * factor)
    return peak


def _endpoint(item: dict) -> str | None:
    api = item.get("api") or {}
    protocol = item.get("recommended_api")
    if protocol not in api:
        protocol = next(iter(api), None)
    if protocol is None:
        return None
    base_url = (api.get(protocol) or {}).get("base_url")
    if not base_url:
        return None
    return base_url + _PROTOCOL_PATHS.get(protocol, "")
