"""Tests for the public Go model list parser.

The fixture is a pinned capture of ``/inference/go/v1/models`` so that a
change in the endpoint's shape shows up as a test failure rather than as
silently wrong prices.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from which_model import token_profiles
from which_model.pricing import default_row
from which_model.schemas import Period, QualifierKind
from which_model.sources import go_catalog

FIXTURE = Path(__file__).parent / "fixtures" / "go-models.json"
PROFILES = Path(__file__).resolve().parent.parent / "data" / "token-profiles.json"


@pytest.fixture(scope="module")
def go():
    return go_catalog.load(FIXTURE.read_text(), source_url="fixture", source_ref="2026-12-04")


def test_an_empty_payload_is_a_failure_not_an_empty_dashboard():
    with pytest.raises(ValueError, match="no chat models"):
        go_catalog.parse({"data": []})


def test_chat_models_only(go):
    """Decision and embedding models are served but are not coding models."""
    assert len(go.models) == 31
    ids = {model.model_id for model in go.models}
    assert "jev-1.14" not in ids
    assert "text-embedding-3-small" not in ids
    assert "glm-5.4" in ids


def test_prices_and_monthly_allowance(go):
    flash = go.by_name()["DeepSeek V4.1 Flash 1017"]
    off_peak = next(r for r in flash.rows if r.qualifier.period == Period.OFF_PEAK)
    assert (off_peak.input_usd, off_peak.output_usd, off_peak.cache_read_usd) == (0.15, 0.6, 0.003)
    assert off_peak.limit.amount_usd == 100
    assert off_peak.limit.unlimited is False


def test_peak_multiplier_adds_a_second_row(go):
    flash = go.by_name()["DeepSeek V4.1 Flash 1017"]
    peak = next(r for r in flash.rows if r.qualifier.period == Period.PEAK)
    assert (peak.input_usd, peak.output_usd, peak.cache_read_usd) == (0.30, 1.20, 0.006)


def test_context_tiers_become_distinct_rows(go):
    grok = go.by_name()["Grok 4.7"]
    assert len(grok.rows) == 2
    low = next(r for r in grok.rows if r.qualifier.kind == QualifierKind.NONE)
    high = next(r for r in grok.rows if r.qualifier.kind == QualifierKind.CONTEXT)
    assert high.qualifier.context_threshold == 200_000
    assert high.qualifier.context_above is True
    assert (low.input_usd, high.input_usd) == (2.0, 4.0)
    assert (low.cache_read_usd, high.cache_read_usd) == (0.5, 1.0)


def test_cache_write_keeps_the_cheapest_ttl(go):
    # GPT-6 Luna prices 30m at $0.125 and 12h at $0.25.
    assert go.by_name()["GPT-6 Luna"].rows[0].cache_write_usd == pytest.approx(0.125)
    # Qwen4 Max prices 5m at $1.875 and 1h at $3.
    assert go.by_name()["Qwen4 Max"].rows[0].cache_write_usd == pytest.approx(1.875)
    # No cache price at all stays None, not zero.
    assert go.by_name()["Grok 4.7"].rows[0].cache_write_usd is None


def test_free_models_are_unlimited(go):
    beam = go.by_name()["Beam Contributor"].rows[0]
    assert beam.free is True
    assert beam.limit.unlimited is True
    assert beam.limit.amount_usd is None


def test_default_row_prefers_off_peak(go):
    ds = default_row(go.by_name()["DeepSeek V4.1 Flash 1017"])
    assert ds is not None
    assert ds.qualifier.period == Period.OFF_PEAK


def test_identity_privacy_and_endpoint(go):
    glm = go.by_name()["GLM-5.4"]
    assert glm.model_id == "glm-5.4"
    assert glm.endpoint == "https://opencode.ai/inference/go/openai/v1/chat/completions"
    assert glm.listed is True
    assert glm.privacy_training == "Not used"
    assert glm.privacy_retention == "0 days"

    beam = go.by_name()["Beam Contributor"]
    assert beam.privacy_training == "Used"
    assert beam.privacy_retention is None


def test_token_profiles_are_applied_by_model_id(go):
    profiles, as_of = token_profiles.load(PROFILES)
    missing = token_profiles.apply(go, profiles, as_of=as_of)

    flash = go.by_name()["DeepSeek V4.1 Flash 1017"]
    assert flash.token_profile is not None
    assert flash.token_profile.output_tokens == 310
    assert flash.profile_source == f"token-profiles ({as_of})"

    # New models have no published profile; they must not inherit one.
    assert "GLM-5.4" in missing
    assert go.by_name()["GLM-5.4"].token_profile is None
