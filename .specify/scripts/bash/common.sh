#!/usr/bin/env bash
# common.sh — shared helpers for the spec-kit scripts. Source this.
set -euo pipefail

repo_root() {
  if git rev-parse --show-toplevel >/dev/null 2>&1; then
    git rev-parse --show-toplevel
  else
    # Fall back to two levels up from this script (.specify/scripts/bash).
    cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd
  fi
}

ROOT="$(repo_root)"
SPECS_DIR="$ROOT/specs"
SPECIFY_DIR="$ROOT/.specify"
TEMPLATES_DIR="$SPECIFY_DIR/templates"

# Highest existing feature number across specs/, e.g. 003 -> prints 3.
highest_feature_number() {
  local n=0 d base num
  [[ -d "$SPECS_DIR" ]] || { echo 0; return; }
  for d in "$SPECS_DIR"/*/; do
    [[ -d "$d" ]] || continue
    base="$(basename "$d")"
    num="${base%%-*}"
    if [[ "$num" =~ ^[0-9]+$ ]]; then
      num=$((10#$num))
      (( num > n )) && n=$num
    fi
  done
  echo "$n"
}

# Current feature dir: the branch name if it matches a specs/ folder, else newest.
current_feature_dir() {
  local branch="" cand
  branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || true)"
  if [[ -n "$branch" && -d "$SPECS_DIR/$branch" ]]; then
    echo "$SPECS_DIR/$branch"; return
  fi
  cand="$(ls -d "$SPECS_DIR"/*/ 2>/dev/null | sort | tail -n1 || true)"
  [[ -n "$cand" ]] && echo "${cand%/}"
}
