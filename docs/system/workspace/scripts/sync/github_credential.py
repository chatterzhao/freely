#!/usr/bin/env python3
"""GitHub write channel: credential discovery + automatic GraphQL->REST downgrade.

A write must not fail just because the credential ``gh`` picked first is weak.
Credentials live in several places (env, credentials.env, the keyring created
by ``gh auth login``), and a weak token can silently shadow a capable one.

This module owns one operation: given a write expressed both as a ``gh``
GraphQL command and as a REST call, try every credential candidate in order and
both channels, and return the first success together with a receipt naming the
credential source and the channel actually used. Only when every candidate on
every channel fails is the write reported as failed, with per-candidate
diagnostics that distinguish ``permission`` from ``missing`` credentials.

No token value is ever logged or returned — only the source label.
"""
from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass, field
from typing import Optional

from freely_user_env import value as freely_env_value
from utf8_text_io import run_text

PERMISSION_MARKERS = (
    "resource not accessible", "permission", "401", "403", "forbidden",
    "bad credentials",
)
AMBIGUOUS_MARKERS = (
    "timeout", "timed out", "502", "503", "504",
    "connection reset", "connection aborted",
)
# Fall back on permission and ambiguous failures. A real validation error (422,
# duplicate, missing label) is a legitimate GraphQL answer and must stay visible.
DOWNGRADE_CLASSES = ("permission", "ambiguous")


@dataclass(frozen=True)
class Candidate:
    """A credential candidate: a stable source label and the env overrides."""

    source: str
    env: dict[str, str]


@dataclass
class WriteResult:
    ok: bool
    result: Optional[subprocess.CompletedProcess] = None
    source: str = ""
    strategy: str = ""
    diagnostics: list[dict[str, str]] = field(default_factory=list)

    @property
    def receipt(self) -> dict:
        receipt: dict = {
            "credential_source": self.source,
            "strategy": self.strategy,
        }
        if not self.ok:
            receipt["diagnostics"] = list(self.diagnostics)
        return receipt


def _candidates() -> list[Candidate]:
    """Probe order: explicit env -> configured file -> gh's own keyring.

    A weak env token still gets the first chance (explicit caller intent), but
    a failure immediately moves to the next candidate instead of aborting the
    whole write. The keyring entry is the implicit fallback and is always last.
    """
    out: list[Candidate] = []
    for key in ("GH_TOKEN", "GITHUB_TOKEN"):
        value = os.environ.get(key)
        if value:
            out.append(Candidate(f"env:{key}", {"GH_TOKEN": value}))
    configured = freely_env_value("GITHUB_ACCESS_TOKEN")
    if configured:
        out.append(Candidate("credentials.env:GITHUB_ACCESS_TOKEN", {"GH_TOKEN": configured}))
    out.append(Candidate("keyring", {}))
    return out


def _env_for(candidate: Candidate) -> dict[str, str]:
    env = dict(os.environ)
    env.update(candidate.env)
    # raw-20261208T105122Z: gh --json must not emit ANSI escapes when the
    # caller environment forces colour; a parse failure here was reported as
    # "platform unreadable" during issue retirement.
    env.update({"NO_COLOR": "1", "CLICOLOR": "0",
                "CLICOLOR_FORCE": "0", "GH_FORCE_TTY": "0"})
    return env


def failure_class(result: subprocess.CompletedProcess) -> str:
    text = ((getattr(result, "stderr", "") or "") + (getattr(result, "stdout", "") or "")).lower()
    if any(marker in text for marker in PERMISSION_MARKERS):
        return "permission"
    if any(marker in text for marker in AMBIGUOUS_MARKERS):
        return "ambiguous"
    return "other"


def first_line(result: subprocess.CompletedProcess) -> str:
    text = ((getattr(result, "stderr", "") or "") or (getattr(result, "stdout", "") or "")).strip()
    return (text.splitlines() or ["unexpected gh failure"])[0][:200]


def _empty_failure() -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess(args=[], returncode=1, stdout="", stderr="no credential candidate succeeded")


def write(
    graphql_args: list[str],
    rest_method: str,
    rest_endpoint: str,
    rest_payload: Optional[dict] = None,
    before_rest=None,
) -> WriteResult:
    """Execute a GitHub write across all credential candidates and channels.

    ``graphql_args`` are passed to ``gh`` directly (e.g. ``issue create ...``).
    ``rest_method``/``rest_endpoint``/``rest_payload`` describe the equivalent
    REST call. ``before_rest(env)`` is an optional hook for REST-only setup
    (e.g. bootstrapping labels), called with the candidate's environment.
    """
    result = WriteResult(ok=False)
    empty = _empty_failure()
    for candidate in _candidates():
        env = _env_for(candidate)
        graphql = run_text(["gh", *graphql_args], capture_output=True, text=True, env=env)
        if graphql.returncode == 0:
            result.ok = True
            result.result = graphql
            result.source = candidate.source
            result.strategy = "graphql"
            return result
        klass = failure_class(graphql)
        result.diagnostics.append({
            "credential": candidate.source,
            "channel": "graphql",
            "class": klass,
            "error": first_line(graphql),
        })
        if klass not in DOWNGRADE_CLASSES:
            continue

        if before_rest is not None:
            before_rest(env)
        cmd = ["gh", "api", "--method", rest_method, rest_endpoint]
        kwargs = {"capture_output": True, "text": True, "env": env}
        if rest_payload is not None:
            cmd += ["--input", "-"]
            kwargs["input"] = json.dumps(rest_payload)
        rest = run_text(cmd, **kwargs)
        if rest.returncode == 0:
            result.ok = True
            result.result = rest
            result.source = candidate.source
            result.strategy = "rest"
            return result
        result.diagnostics.append({
            "credential": candidate.source,
            "channel": "rest",
            "class": failure_class(rest),
            "error": first_line(rest),
        })

    result.result = empty
    return result
