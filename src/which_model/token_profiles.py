"""Per-request token profiles, carried over from the docs.

The estimated-requests table in ``go.mdx`` was the only place OpenCode
published the token shape of a typical Go request (input, cached and output
tokens). The site V2 rewrite removed that table and the public model list
has nothing equivalent, so the last published values live in
``data/token-profiles.json``, keyed by model id.

A model with no entry gets no profile. The dashboard then shows ``-`` in the
budget columns instead of inferring a profile from a sibling model: a guessed
verbosity would silently distort every cost comparison.
"""

from __future__ import annotations

import json
from pathlib import Path

from .schemas import GoCatalog, TokenProfile

PATH = Path("data/token-profiles.json")


def load(path: Path = PATH) -> tuple[dict[str, TokenProfile], str | None]:
    """Return ``({model_id: profile}, as_of)``; empty when the file is absent."""
    if not path.exists():
        return {}, None
    payload = json.loads(path.read_text(encoding="utf-8"))
    profiles = {
        model_id: TokenProfile(**values)
        for model_id, values in (payload.get("profiles") or {}).items()
    }
    return profiles, payload.get("as_of")


def apply(
    catalog: GoCatalog,
    profiles: dict[str, TokenProfile],
    *,
    as_of: str | None = None,
) -> list[str]:
    """Attach profiles by model id and return the names left without one."""
    source = f"token-profiles ({as_of})" if as_of else "token-profiles"
    missing: list[str] = []
    for model in catalog.models:
        # A free model has no allowance to spend, so verbosity would not change
        # any budget number; do not ask for a profile it cannot need.
        if model.rows and all(row.free for row in model.rows):
            continue
        profile = profiles.get(model.model_id or "")
        if profile is None:
            missing.append(model.name)
            continue
        model.token_profile = profile
        model.profile_source = source
    return missing
