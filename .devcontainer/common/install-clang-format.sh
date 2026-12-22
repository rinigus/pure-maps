#!/usr/bin/env bash
set -euo pipefail

# Keep the formatter used by CI and development containers in sync.
pipx install clang-format==23.1.8
