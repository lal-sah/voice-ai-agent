#!/usr/bin/env bash
# check-prerequisites.sh [--for plan|tasks|implement]
# Verifies the artifacts required by the next lifecycle stage exist and are clean.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

stage="plan"
[[ "${1:-}" == "--for" && -n "${2:-}" ]] && stage="$2"

dir="$(current_feature_dir)"
[[ -n "$dir" ]] || { echo "FAIL: no feature dir under specs/." >&2; exit 1; }

fail=0
need() { [[ -f "$dir/$1" ]] || { echo "FAIL: missing $dir/$1" >&2; fail=1; }; }

case "$stage" in
  plan)
    need spec.md
    grep -q "NEEDS CLARIFICATION" "$dir/spec.md" 2>/dev/null && { echo "FAIL: spec.md has open clarifications." >&2; fail=1; } || true
    ;;
  tasks)
    need spec.md; need plan.md
    ;;
  implement)
    need spec.md; need plan.md; need tasks.md
    ;;
  *)
    echo "unknown stage: $stage (use plan|tasks|implement)" >&2; exit 2 ;;
esac

if [[ "$fail" -eq 0 ]]; then
  echo "OK: prerequisites for '$stage' satisfied in $dir"
else
  exit 1
fi
