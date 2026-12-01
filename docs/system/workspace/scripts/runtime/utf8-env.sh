#!/usr/bin/env bash
# Shared entry hardening: every child Python speaks UTF-8 regardless of the
# host code page (cp936 on Windows) or LC_ALL. Source this before the first
# python3 invocation in bin/ entrypoints.
export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8
