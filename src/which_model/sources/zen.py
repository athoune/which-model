"""The live Go models endpoint.

``/zen/go/v1/models`` tells us what the service actually serves right now.
It answers with the same rich models.dev entries as the public Go list, but
we only keep the ids: this source exists to *check* the catalog, and
disagreements are surfaced rather than hidden.

The catalog only models chat models, so decision and embedding models are
filtered out of the served set; calling them undocumented would be noise.
"""

from __future__ import annotations

import json

URL = "https://opencode.ai/zen/go/v1/models"


def parse(data: dict) -> list[str]:
    """Return the served chat model ids, in the order the endpoint lists them."""
    return [
        entry["id"]
        for entry in data.get("data", [])
        if "id" in entry and entry.get("type", "chat") == "chat"
    ]


def load(text: str) -> list[str]:
    return parse(json.loads(text))
