#!/usr/bin/env bash
# setup-plan.sh — seed plan.md + tasks.md in the current feature dir from the
# templates, refusing if the spec still has open clarifications.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

dir="$(current_feature_dir)"
[[ -n "$dir" && -f "$dir/spec.md" ]] || { echo "No current feature spec found. Run create-new-feature.sh first." >&2; exit 1; }

if grep -q "NEEDS CLARIFICATION" "$dir/spec.md"; then
  echo "Refusing: $dir/spec.md still has [NEEDS CLARIFICATION] markers. Run /clarify first." >&2
  exit 1
fi

feature="$(basename "$dir")"
[[ -f "$dir/plan.md" ]]  || sed "s/\[FEATURE NAME\]/$feature/; s/\[###-short-slug\]/$feature/; s/\[DATE\]/$(date +%F)/" "$TEMPLATES_DIR/plan-template.md"  > "$dir/plan.md"
[[ -f "$dir/tasks.md" ]] || sed "s/\[FEATURE NAME\]/$feature/; s/\[###-short-slug\]/$feature/" "$TEMPLATES_DIR/tasks-template.md" > "$dir/tasks.md"

echo "$dir/plan.md"
