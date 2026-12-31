#!/usr/bin/env bash
# create-new-feature.sh "<feature description>"
# Creates specs/<NNN>-<slug>/ seeded from the spec template, and (if this is a
# git repo) a matching feature branch. Prints the new spec path.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

desc="${*:-}"
[[ -n "$desc" ]] || { echo "usage: create-new-feature.sh \"<feature description>\"" >&2; exit 2; }

num=$(( $(highest_feature_number) + 1 ))
id="$(printf '%03d' "$num")"
slug="$(echo "$desc" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | sed 's/^-//; s/-$//' | cut -c1-40)"
feature="${id}-${slug}"
dir="$SPECS_DIR/$feature"

mkdir -p "$dir/contracts"
if [[ -f "$TEMPLATES_DIR/spec-template.md" ]]; then
  sed "s/\[FEATURE NAME\]/$desc/; s/\[###-short-slug\]/$feature/; s/\[DATE\]/$(date +%F)/" \
    "$TEMPLATES_DIR/spec-template.md" > "$dir/spec.md"
else
  echo "# Feature Specification: $desc" > "$dir/spec.md"
fi

if git rev-parse --show-toplevel >/dev/null 2>&1; then
  git checkout -b "$feature" >/dev/null 2>&1 || git checkout "$feature" >/dev/null 2>&1 || true
fi

echo "$dir/spec.md"
