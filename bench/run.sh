#!/usr/bin/env bash
# Writes a fium run file (K1) to stdout: what reading the context costs, how big
# the kit is, and how much of the test suite passes.
set -u
here="$(cd "$(dirname "$0")/.." && pwd)"
LORE="$here/bin/lore"
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
cd "$t" && git init -q && git config user.email b@b && git config user.name b
echo x >f && git add f && git commit -qm init
"$LORE" in bench >/dev/null
"$LORE" note goal "keep the parser under 10 ms"
"$LORE" note decide "FIRSTDECISION keep the lexer hand-written"
"$LORE" note dead "DEADEND \`re2c\` output is 40% slower"
log="$(git rev-parse --git-common-dir)/lore/log"
awk 'BEGIN{for(i=0;i<1000;i++)printf "2026-01-01T00:00:00Z\tbench\tabc1234\tdid\tstep %d of a long task with a typical sentence of progress\n", i}' >>"$log"
"$LORE" note next "profile tokenize() in src/parse.c"
report=$("$LORE" in other); in_bytes=$(printf '%s\n' "$report" | wc -c | tr -d ' ')
# of the four things a new agent needs (goal, oldest decision, a dead end, next), how many lore in still shows
probes=0; for p in "GOAL: keep the parser" FIRSTDECISION DEADEND "NEXT: profile"; do printf '%s\n' "$report" | grep -qF -- "$p" && probes=$((probes+1)); done
loc=$(grep -cv '^\s*\(#.*\)\?$' "$LORE")
line=$("$here/test/run.sh" 2>/dev/null | tail -1)
pass=${line%/*}; total=${line#*/}
rate=$(awk -v p="$pass" -v t="$total" 'BEGIN{printf "%.3f", (t>0)?p/t:0}')
cd "$here"
dirty=$([ -n "$(git status --porcelain)" ] && echo true || echo false)
printf '{"commit":"%s","dirty":%s,"metrics":{"in_bytes":{"dir":"lower","kind":"bytes","samples":[%s]},"script_loc":{"dir":"lower","kind":"loc","samples":[%s]},"test_pass_rate":{"dir":"higher","kind":"quality","samples":[%s]},"probes":{"dir":"higher","kind":"quality","samples":[%s]}},"limits":{"in_bytes":6000}}\n' \
  "$(git rev-parse HEAD)" "$dirty" "$in_bytes" "$loc" "$rate" "$probes"
