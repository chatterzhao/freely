#!/usr/bin/env python3
"""Platform capability roles (raw-20261207T072749Z).

The platform set used to be an un-role'd collection, so one flaky platform
blocked the whole lifecycle.  Roles split four distinct semantics apart:

  * primary - authoritative for issue facts, claiming, code push, PR, merge
  * intake  - issue entry only: read + best-effort write, NEVER a fact source
  * ci      - capability role: receives branch pushes to trigger Actions

Roles are **opt-in**.  With no ``FREELY_PRIMARY_PLATFORM`` configured, every
configured platform stays authoritative (today's semantics) and a one-shot
migration hint is surfaced by the guarded command receipt -- never a silent
behaviour change.  This is what keeps single-platform projects unchanged.

This module is pure (no I/O beyond reading the passed mapping), so it is cheap
to unit test and safe to import from bash gate wrappers.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True)
class PlatformRoles:
    primary: str | None = None
    intake: tuple[str, ...] = ()
    ci: str | None = None
    ci_required: bool = False
    legacy: bool = True
    diagnostics: tuple[str, ...] = field(default_factory=tuple)

    @property
    def role_based(self) -> bool:
        return self.primary is not None


def _split(value: object) -> tuple[str, ...]:
    return tuple(item.strip() for item in str(value or "").split(",") if item.strip())


def _truthy(value: object) -> bool:
    return str(value or "").strip().lower() in {"1", "true", "yes", "on"}


_ROLE_KEYS = (
    "FREELY_PRIMARY_PLATFORM",
    "FREELY_INTAKE_PLATFORMS",
    "FREELY_CI_PLATFORM",
    "FREELY_CI_REQUIRED",
)


def read_config_roles(project: object) -> dict[str, str]:
    """Read role variables from ``<project>/.freely/config.toml``.

    raw-20261211T010338Z: Python-side callers used env only, so a project
    configured via config.toml (gitee primary / github intake) silently fell
    back to legacy all-platform behaviour. I/O stays isolated in this helper;
    resolve_roles remains pure when no project is supplied.
    """
    if not project:
        return {}
    import tomllib
    from pathlib import Path

    cfg = Path(str(project)) / ".freely" / "config.toml"
    if not cfg.is_file():
        return {}
    try:
        data = tomllib.loads(cfg.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return {key: str(data[key]) for key in _ROLE_KEYS if data.get(key) is not None}


def resolve_roles(
    configured_platforms: Iterable[str],
    environ: Mapping[str, str] | None = None,
    project: object = None,
) -> PlatformRoles:
    """Resolve roles from environment configuration.

    ``configured_platforms`` is the authoritative platform list (the old
    ``FREELY_REPO_PLATFORMS``).  Environment keys:

      FREELY_PRIMARY_PLATFORM   authoritative platform (empty => legacy)
      FREELY_INTAKE_PLATFORMS   comma-separated issue-entry platforms
                                (default: every configured platform except primary)
      FREELY_CI_PLATFORM        platform receiving CI branch pushes
      FREELY_CI_REQUIRED        0/1 (default 0: advisory, non-blocking)

    Unknown / misconfigured roles are recorded as diagnostics rather than
    silently dropped (LAWS.md 4f/4g: no silent degradation).
    """
    env = dict(environ) if environ is not None else {}
    # config.toml is a fallback: an explicitly exported environment value
    # always wins, preserving opt-in semantics and existing callers.
    if project is None:
        project = env.get("FREELY_PROJECT_ROOT") or ""
    for key, value in read_config_roles(project).items():
        env.setdefault(key, value)
    configured = tuple(dict.fromkeys(str(p).strip() for p in configured_platforms if str(p).strip()))
    configured_set = set(configured)

    primary = str(env.get("FREELY_PRIMARY_PLATFORM") or "").strip() or None
    diagnostics: list[str] = []
    if primary is not None and primary not in configured_set:
        diagnostics.append(f"FREELY_PRIMARY_PLATFORM={primary!r} is not in configured platforms")
        # Fail closed (raw-20261212T045433Z §A): an unconfigured primary must
        # never silently degrade to legacy all-platform mode or become a mirror
        # of another platform. Keep it role-based with the declared value so
        # every consumer either resolves the declared platform or blocks on the
        # diagnostic; callers (raw-reconciliation-gate, guarded scripts) turn
        # diagnostics into an explicit failure. Only an *absent* primary means
        # legacy.

    explicit_intake = bool(str(env.get("FREELY_INTAKE_PLATFORMS") or "").strip())
    intake = _split(env.get("FREELY_INTAKE_PLATFORMS"))
    if not explicit_intake and primary is not None:
        intake = tuple(p for p in configured if p != primary)
    unknown_intake = [p for p in intake if p not in configured_set]
    if unknown_intake:
        diagnostics.append(f"FREELY_INTAKE_PLATFORMS unknown: {', '.join(unknown_intake)}")

    ci = str(env.get("FREELY_CI_PLATFORM") or "").strip() or None
    if ci is not None and ci not in configured_set:
        diagnostics.append(f"FREELY_CI_PLATFORM={ci!r} is not in configured platforms")
    ci_required = _truthy(env.get("FREELY_CI_REQUIRED"))

    return PlatformRoles(
        primary=primary,
        intake=tuple(dict.fromkeys(intake)),
        ci=ci,
        ci_required=ci_required,
        legacy=primary is None,
        diagnostics=tuple(diagnostics),
    )
