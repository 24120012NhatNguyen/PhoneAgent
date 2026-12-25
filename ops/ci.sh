#!/usr/bin/env bash
set -euo pipefail
umask 077
PA_CI_HOME=$(realpath -m "${PA_CI_HOME:-$HOME/.local/share/phoneagent-ci}")
export PA_CI_HOME
cd "$(dirname "$0")/.."
exec nice -n 10 ionice -c 3 python3 -B ops/ci/ci.py "$@"
