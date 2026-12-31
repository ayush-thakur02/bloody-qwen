#!/bin/sh
# Builds ./bloody-qwen for this computer's CPU, or for any x86-64-v3 CPU with --portable.
set -eu
cd "$(dirname "$0")/.."
command -v blood >/dev/null || { echo "Blood is not installed: https://github.com/anomalyco/blood" >&2; exit 1; }
case "${1:-}" in
    "") BLOOD_CPU=native blood build -o bloody-qwen ;;
    --portable) blood build -o bloody-qwen ;;
    *) echo "usage: scripts/build.sh [--portable]" >&2; exit 2 ;;
esac
