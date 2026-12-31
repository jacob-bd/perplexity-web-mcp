"""Tests for model-specific MCP tool routing."""

from __future__ import annotations

import asyncio
import ctypes
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import MagicMock, patch

import pytest

from perplexity_web_mcp import catalog, shared
from perplexity_web_mcp.exceptions import FileUploadError, FileValidationError
from perplexity_web_mcp.mcp import server
from perplexity_web_mcp.models import Models
from perplexity_web_mcp.shared import resolve_model


def test_current_model_tools_route_to_live_identifiers() -> None:
    cases = (
        (server.pplx_gpt62_sol, Models.GPT_62_SOL),
        (server.pplx_gpt62_sol_thinking, Models.GPT_62_SOL_THINKING),
        (server.pplx_gpt63_astra, Models.GPT_63_ASTRA),
        (server.pplx_gpt63_astra_thinking, Models.GPT_63_ASTRA_THINKING),
        (server.pplx_gemini_helium, Models.GEMINI_HELIUM),
        (server.pplx_gemini_helium_thinking, Models.GEMINI_HELIUM_THINKING),
        (server.pplx_gemini4_neon, Models.GEMINI_4_NEON),
        (server.pplx_gemini4_neon_thinking, Models.GEMINI_4_NEON_THINKING),
        (server.pplx_claude_sonnet, Models.CLAUDE_55_SONNET),
        (server.pplx_claude_sonnet_think, Models.CLAUDE_55_SONNET_THINKING),
        (server.pplx_claude_opus, Models.CLAUDE_55_OPUS),
        (server.pplx_claude_opus_think, Models.CLAUDE_55_OPUS_THINKING),
        (server.pplx_claude_fable52, Models.CLAUDE_FABLE_52),
        (server.pplx_claude_fable52_think, Models.CLAUDE_FABLE_52_THINKING),
        (server.pplx_grok47, Models.GROK_47),
        (server.pplx_grok47_thinking, Models.GROK_47_THINKING),
        (server.pplx_nemotron, Models.NEMOTRON_3_5_SUPER),
        (server.pplx_glm53, Models.GLM_5_3),
        (server.pplx_kimi_k3, Models.KIMI_K3),
    )

    with patch.object(server, "ask", return_value="ok") as mock_ask:
        for tool, model in cases:
            assert tool.fn("question", "none", "conversation") == "ok"
            mock_ask.assert_called_with("question", model, "none", "conversation")


def test_query_accepts_live_picker_identifiers_with_thinking(tmp_path, monkeypatch) -> None:
    snapshot = Path(__file__).resolve().parents[1] / "scripts" / "reference_model_config.json"
    entries = catalog.parse_models_config(json.loads(snapshot.read_text(encoding="utf-8")))
    monkeypatch.setattr(catalog, "CATALOG_CACHE_FILE", tmp_path / "models.json")
    assert catalog.save_catalog(entries)

    # Exercise FastMCP validation as well as the underlying query function.
    with patch.object(server, "ask", return_value="ok") as ask:
        asyncio.run(server.pplx_query.run({"query": "question", "model": "geminineon", "thinking": True}))
        assert ask.call_args.args[1] == Models.GEMINI_4_NEON_THINKING


def test_smart_query_forwards_conversation_id() -> None:
    with (
        patch.object(server, "load_preferences", return_value={}),
        patch.object(server, "smart_ask") as mock_smart,
    ):
        mock_smart.return_value.format_response.return_value = "ok"
        assert server.pplx_smart_query.fn("follow-up", conversation_id="conv-1") == "ok"
        mock_smart.assert_called_once_with(
            "follow-up", intent="standard", source_focus="web", conversation_id="conv-1", files=None
        )


def test_removed_model_tools_are_not_exposed() -> None:
    for name in (
        "pplx_gpt54",
        "pplx_gpt54_thinking",
        "pplx_gpt55",
        "pplx_gpt55_thinking",
        "pplx_gpt56_terra",
        "pplx_gpt56_sol",
        "pplx_gpt61_sol",
        "pplx_gpt61_sol_thinking",
        "pplx_gpt6_astra",
        "pplx_gpt6_astra_thinking",
        "pplx_gemini4_carbon",
        "pplx_gemini4_carbon_thinking",
        "pplx_gemini4_hydrogen",
        "pplx_gemini4_hydrogen_thinking",
        "pplx_grok45",
        "pplx_gemini_pro_think",
        "pplx_glm52",
        "pplx_kimi_k26",
        "pplx_nemotron_thinking",
    ):
        assert not hasattr(server, name), name


def test_council_docstring_lists_every_eligible_and_max_only_model() -> None:
    """#57: the pplx_council docstring is what agents inject into planning verbatim, so its
    roster and Max-only warning must stay in sync with the metadata-derived constants."""
    from perplexity_web_mcp.shared import (
        COUNCIL_ELIGIBLE_MODEL_NAMES,
        MAX_ONLY_MODEL_NAMES,
        THINKING_TOGGLEABLE,
    )

    doc = server.pplx_council.fn.__doc__
    assert doc

    for name in COUNCIL_ELIGIBLE_MODEL_NAMES:
        assert name in doc, f"council docstring missing eligible model: {name}"

    max_only_lines = [line for line in doc.splitlines() if "Max-only" in line]
    assert max_only_lines
    for line in max_only_lines:
        for name in MAX_ONLY_MODEL_NAMES:
            assert name in line, f"Max-only line omits {name}: {line.strip()}"

    # Every toggleable council model must appear in the thinking description.
    normalized = " ".join(doc.split())
    thinking_desc = normalized[normalized.index("Enable extended thinking") :]
    for name in THINKING_TOGGLEABLE:
        assert name in thinking_desc, f"thinking doc omits toggleable model: {name}"


def test_mcp_auth_preserves_totp_challenge_between_calls() -> None:
    """MCP clients can submit TOTP after the email OTP callback requests it."""
    session = MagicMock()
    server._set_auth_session({"session": session, "email": "user@example.com"})

    try:
        with (
            patch.object(server, "resolve_redirect_url", return_value="https://callback"),
            patch.object(server, "follow_auth_callback", return_value="challenge-123"),
            patch.object(server, "verify_totp") as verify,
            patch.object(server, "extract_session_token", return_value="session-token"),
            patch.object(server, "save_token", return_value=True),
            patch("perplexity_web_mcp.cli.auth.get_user_info", return_value=None),
        ):
            first = server.pplx_auth_complete.fn("user@example.com", "654321")
            second = server.pplx_auth_complete.fn("user@example.com", totp_code="123456")

        assert first.startswith("TOTP_REQUIRED")
        assert second.startswith("SUCCESS")
        verify.assert_called_once_with(session, "challenge-123", "123456")
    finally:
        server._clear_auth_session()


def test_mcp_server_main_transports() -> None:
    """Test that mcp main correctly forwards transport choices."""
    with (
        patch.object(server.mcp, "run") as mock_run,
        patch.object(server, "get_running_daemon_pid", return_value=None),
        patch.object(server, "is_port_in_use", return_value=False),
        patch.object(server, "acquire_daemon_lock", return_value=True),
        patch.object(server, "release_daemon_lock"),
    ):
        # Default stdio
        server.main()
        mock_run.assert_called_with(transport="stdio")

        # Explicit SSE
        server.main(transport="sse", host="127.0.0.1", port=9000)
        mock_run.assert_called_with(transport="sse", host="127.0.0.1", port=9000)

        # Explicit streamable-http
        server.main(transport="streamable-http", host="127.0.0.1", port=8000)
        mock_run.assert_called_with(transport="streamable-http", host="127.0.0.1", port=8000)


def test_daemon_pid_lifecycle(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(server, "CONFIG_DIR", tmp_path)

    port = 8999
    assert server.get_running_daemon_pid(port) is None

    # Acquire lock
    assert server.acquire_daemon_lock(port) is True
    pid_path = server.get_daemon_pid_path(port)
    assert pid_path.exists()
    assert server.get_running_daemon_pid(port) is not None

    # Release lock
    server.release_daemon_lock(port)
    assert not pid_path.exists()
    assert server.get_running_daemon_pid(port) is None


@pytest.mark.parametrize(
    ("open_result", "last_error", "wait_result", "expected"),
    (
        (0, 87, None, False),
        (0, 5, None, True),
        (123, 0, 0x00000102, True),
        (123, 0, 0x00000000, False),
        (123, 0, 0xFFFFFFFF, True),
    ),
)
def test_windows_pid_probe_is_non_destructive_and_conservative(
    open_result: int,
    last_error: int,
    wait_result: int | None,
    expected: bool,
) -> None:
    kernel32 = MagicMock()
    kernel32.OpenProcess.return_value = open_result
    kernel32.WaitForSingleObject.return_value = wait_result

    with (
        patch.object(ctypes, "WinDLL", return_value=kernel32, create=True) as win_dll,
        patch.object(ctypes, "get_last_error", return_value=last_error, create=True),
    ):
        assert server._is_windows_pid_running(4242) is expected

    win_dll.assert_called_once_with("kernel32", use_last_error=True)
    kernel32.OpenProcess.assert_called_once_with(0x00100000, False, 4242)
    if open_result:
        kernel32.WaitForSingleObject.assert_called_once_with(open_result, 0)
        kernel32.CloseHandle.assert_called_once_with(open_result)
    else:
        kernel32.WaitForSingleObject.assert_not_called()
        kernel32.CloseHandle.assert_not_called()


def test_is_pid_running_uses_windows_probe() -> None:
    with (
        patch.object(server.sys, "platform", "win32"),
        patch.object(server, "_is_windows_pid_running", return_value=True) as probe,
        patch.object(server.os, "kill") as kill,
    ):
        assert server.is_pid_running(4242) is True

    probe.assert_called_once_with(4242)
    kill.assert_not_called()


def test_is_pid_running_rejects_out_of_range_windows_pid() -> None:
    with (
        patch.object(server.sys, "platform", "win32"),
        patch.object(server, "_is_windows_pid_running") as probe,
        patch.object(server.os, "kill") as kill,
    ):
        assert server.is_pid_running(0x100000000) is False

    probe.assert_not_called()
    kill.assert_not_called()


def test_windows_live_pid_file_is_retained_and_blocks_duplicate(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(server, "CONFIG_DIR", tmp_path)
    port = 8995
    pid_path = server.get_daemon_pid_path(port)
    pid_path.write_text("4242", encoding="utf-8")

    with (
        patch.object(server.sys, "platform", "win32"),
        patch.object(server, "_is_windows_pid_running", return_value=True) as probe,
    ):
        assert server.get_running_daemon_pid(port) == 4242
        assert pid_path.exists()
        assert server.acquire_daemon_lock(port) is False

    probe.assert_called_once_with(4242)


def test_windows_pid_probe_treats_unexpected_api_error_as_running() -> None:
    with (
        patch.object(server.sys, "platform", "win32"),
        patch.object(ctypes, "WinDLL", side_effect=OSError("probe unavailable"), create=True),
    ):
        assert server.is_pid_running(4242) is True


def test_windows_pid_probe_error_preserves_pid_file(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(server, "CONFIG_DIR", tmp_path)
    pid_path = server.get_daemon_pid_path(8994)
    pid_path.write_text("4242", encoding="utf-8")

    with patch.object(server, "is_pid_running", side_effect=RuntimeError("probe unavailable")):
        assert server.get_running_daemon_pid(8994) == 4242

    assert pid_path.exists()


@pytest.mark.skipif(sys.platform != "win32", reason="requires Windows process APIs")
def test_windows_pid_probe_preserves_live_child() -> None:
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        assert server.is_pid_running(child.pid) is True
        assert child.poll() is None
    finally:
        child.terminate()
        child.wait(timeout=10)

    assert server.is_pid_running(child.pid) is False


def test_daemon_stale_pid_cleanup(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(server, "CONFIG_DIR", tmp_path)
    port = 8998
    pid_path = server.get_daemon_pid_path(port)
    pid_path.write_text("99999999", encoding="utf-8")

    with patch.object(server, "is_pid_running", return_value=False):
        assert server.get_running_daemon_pid(port) is None
        assert not pid_path.exists()


def test_daemon_lock_acquisition_is_atomic(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(server, "CONFIG_DIR", tmp_path)
    port = 8997

    assert server.acquire_daemon_lock(port) is True
    assert server.acquire_daemon_lock(port) is False


def test_mcp_server_rejects_remote_binding_without_authentication() -> None:
    with (
        patch.object(server, "get_running_daemon_pid", return_value=None),
        patch.object(server, "is_port_in_use", return_value=False),
        patch.object(server.mcp, "run"),
        pytest.raises(SystemExit) as exc,
    ):
        server.main(transport="sse", host="0.0.0.0", port=8996)

    assert exc.value.code == 1


def test_mcp_server_main_duplicate_daemon_guard() -> None:
    with patch.object(server, "get_running_daemon_pid", return_value=12345):
        with pytest.raises(SystemExit) as exc:
            server.main(transport="sse", port=8000)
        assert exc.value.code == 1


def test_mcp_server_main_port_in_use_guard() -> None:
    with patch.object(server, "get_running_daemon_pid", return_value=None):
        with patch.object(server, "is_port_in_use", return_value=True):
            with pytest.raises(SystemExit) as exc:
                server.main(transport="sse", port=8000)
            assert exc.value.code == 1


class TestPplxQueryPreferences:
    """#51: pplx_query resolves saved defaults and explicit values win."""

    def test_saved_model_used_when_omitted(self) -> None:
        with (
            patch.object(server, "load_preferences", return_value={"model": "sonar"}),
            patch.object(server, "ask", return_value="ok") as mock_ask,
        ):
            assert server.pplx_query.fn("question") == "ok"
        assert mock_ask.call_args.args[1] == resolve_model("sonar", thinking=False)

    def test_saved_thinking_and_source_used_when_omitted(self) -> None:
        prefs = {"thinking": True, "source": "academic"}
        with (
            patch.object(server, "load_preferences", return_value=prefs),
            patch.object(server, "ask", return_value="ok") as mock_ask,
        ):
            assert server.pplx_query.fn("question", model="gpt62_sol") == "ok"
        assert mock_ask.call_args.args[1] == resolve_model("gpt62_sol", thinking=True)
        assert mock_ask.call_args.args[2] == "academic"

    def test_explicit_model_beats_saved_preference(self) -> None:
        with (
            patch.object(server, "load_preferences", return_value={"model": "sonar"}),
            patch.object(server, "ask", return_value="ok") as mock_ask,
        ):
            assert server.pplx_query.fn("question", model="auto") == "ok"
        assert mock_ask.call_args.args[1] == resolve_model("auto", thinking=False)


class TestMcpAttachments:
    """#56: pplx_query and pplx_smart_query accept files and surface file errors as text."""

    def test_query_forwards_files(self) -> None:
        with (
            patch.object(server, "load_preferences", return_value={}),
            patch.object(server, "ask", return_value="ok") as mock_ask,
        ):
            assert server.pplx_query.fn("q", files=["/tmp/report.pdf"]) == "ok"
        assert mock_ask.call_args.kwargs["files"] == ["/tmp/report.pdf"]

    def test_query_returns_file_validation_error_as_text(self) -> None:
        error = FileValidationError("/tmp/huge.pdf", "file too big")
        with (
            patch.object(server, "load_preferences", return_value={}),
            patch.object(server, "ask", side_effect=error),
        ):
            assert server.pplx_query.fn("q", files=["/tmp/huge.pdf"]) == str(error)

    def test_smart_query_forwards_files(self) -> None:
        with (
            patch.object(server, "load_preferences", return_value={}),
            patch.object(server, "smart_ask") as mock_smart,
        ):
            mock_smart.return_value.format_response.return_value = "ok"
            assert server.pplx_smart_query.fn("q", files=["/tmp/report.pdf"]) == "ok"
        assert mock_smart.call_args.kwargs["files"] == ["/tmp/report.pdf"]

    def test_smart_query_returns_file_upload_error_as_text(self) -> None:
        error = FileUploadError("/tmp/report.pdf", "upload failed")
        with (
            patch.object(server, "load_preferences", return_value={}),
            patch.object(server, "smart_ask", side_effect=error),
        ):
            assert server.pplx_smart_query.fn("q", files=["/tmp/report.pdf"]) == str(error)


class TestMcpSavedSourceDefault:
    """#58: pplx_ask and pplx_smart_query honor the saved source default when omitted."""

    def test_ask_uses_saved_source_when_omitted(self) -> None:
        with (
            patch.object(server, "load_preferences", return_value={"source": "academic"}),
            patch.object(server, "ask", return_value="ok") as mock_ask,
        ):
            assert server.pplx_ask.fn("q") == "ok"
        assert mock_ask.call_args.args[2] == "academic"

    def test_ask_explicit_source_beats_saved(self) -> None:
        with (
            patch.object(server, "load_preferences", return_value={"source": "academic"}),
            patch.object(server, "ask", return_value="ok") as mock_ask,
        ):
            assert server.pplx_ask.fn("q", source_focus="finance") == "ok"
        assert mock_ask.call_args.args[2] == "finance"

    def test_ask_defaults_to_web_without_pref(self) -> None:
        with (
            patch.object(server, "load_preferences", return_value={}),
            patch.object(server, "ask", return_value="ok") as mock_ask,
        ):
            assert server.pplx_ask.fn("q") == "ok"
        assert mock_ask.call_args.args[2] == "web"

    def test_smart_query_uses_saved_source_when_omitted(self) -> None:
        with (
            patch.object(server, "load_preferences", return_value={"source": "social"}),
            patch.object(server, "smart_ask") as mock_smart,
        ):
            mock_smart.return_value.format_response.return_value = "ok"
            assert server.pplx_smart_query.fn("q") == "ok"
        assert mock_smart.call_args.kwargs["source_focus"] == "social"

    def test_smart_query_explicit_source_beats_saved(self) -> None:
        with (
            patch.object(server, "load_preferences", return_value={"source": "social"}),
            patch.object(server, "smart_ask") as mock_smart,
        ):
            mock_smart.return_value.format_response.return_value = "ok"
            assert server.pplx_smart_query.fn("q", source_focus="finance") == "ok"
        assert mock_smart.call_args.kwargs["source_focus"] == "finance"


class TestMcpStrictModelResolution:
    """#61: MCP tools error (not silently guess) on unresolvable model names."""

    @pytest.fixture(autouse=True)
    def _offline_catalog_but_authoritative(self, monkeypatch):
        # Simulate an authoritative catalog fetch that still lacks the bad name.
        monkeypatch.setattr(shared, "_lazy_refresh_catalog", lambda: True)
        monkeypatch.setattr(shared, "cached_live_model", lambda name, thinking=False: None)

    def test_query_returns_model_resolution_error_as_text(self) -> None:
        with patch.object(server, "load_preferences", return_value={}):
            result = server.pplx_query.fn("q", model="claude_sonet")
        assert "Unknown model 'claude_sonet'" in result

    def test_council_error_names_failing_member(self) -> None:
        result = server.pplx_council.fn("q", models="claude_sonnet,bogus_member")
        assert "bogus_member" in result

    def test_council_error_names_bad_chairman(self) -> None:
        result = server.pplx_council.fn("q", chairman="bogus_chair")
        assert "bogus_chair" in result
