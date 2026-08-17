from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

from hedge_fund.llm.codex_cli import CodexCLIClient
from hedge_fund.llm.client import make_llm
from hedge_fund.llm.registry import env_var_for, is_supported


def test_factory_builds_codex_without_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    client = make_llm("codex-cli")
    assert isinstance(client, CodexCLIClient)
    assert client.model == "codex-cli"
    assert is_supported("Codex CLI")
    assert env_var_for("Codex CLI") is None


def test_complete_uses_read_only_structured_exec(monkeypatch, tmp_path):
    monkeypatch.setattr("shutil.which", lambda _: "/tmp/codex")
    seen = {}

    def fake_run(command, **kwargs):
        seen["command"] = command
        output = Path(command[command.index("--output-last-message") + 1])
        output.write_text(
            json.dumps({"signal": "bullish", "confidence": 70, "reasoning": "trend"}),
            encoding="utf-8",
        )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr("subprocess.run", fake_run)
    result = json.loads(CodexCLIClient().complete("system", "user"))
    assert result["signal"] == "bullish"
    assert "--ephemeral" in seen["command"]
    assert seen["command"][seen["command"].index("--sandbox") + 1] == "read-only"
