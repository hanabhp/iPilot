"""Tests for the rolling-window quota model."""

from __future__ import annotations

import pytest

from ipilot.quota_model import DEFAULT_QUOTAS, QuotaModel, QuotaSpec


class TestQuotaSpecs:
    def test_default_providers_present(self) -> None:
        for name in ("claude_pro", "claude_max_5x", "chatgpt_plus", "apple_pcc"):
            assert name in DEFAULT_QUOTAS

    def test_caps_strictly_positive(self) -> None:
        for spec in DEFAULT_QUOTAS.values():
            assert spec.cap_tokens > 0
            assert spec.window_seconds > 0


class TestQuotaModel:
    def test_initial_history_empty(self) -> None:
        m = QuotaModel()
        for name in m.specs:
            assert m._history[name] == []

    @pytest.mark.skip(reason="consume() is a stub; un-skip when implemented")
    def test_consume_then_remaining_decreases(self) -> None:
        m = QuotaModel()
        before = m.remaining("claude_pro", timestamp=0.0)
        m.consume("claude_pro", timestamp=0.0, tokens=1000)
        after = m.remaining("claude_pro", timestamp=0.0)
        assert after == before - 1000
