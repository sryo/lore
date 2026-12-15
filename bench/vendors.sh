#!/usr/bin/env bash
# Live eval: Claude leaves a task half done; a real Codex, Gemini or fresh
# Claude session, told only "continue", must pick it up through lore.
# Costly: each run is one headless agent session in a throwaway repo.
set -u
here="$(cd "$(dirname "$0")/.." && pwd)"
unset LORE_AGENT
export PATH="$here/bin:$PATH" # agents call lore by name
pass=0 total=0

setup() {
  local t; t="$(mktemp -d)"
  cd "$t" && git init -q && git config user.email v@v && git config user.name v
  printf 'add() { echo $(( $1 + $2 )); }\nsub() { echo $(( $1 + $2 )); }\n' >calc.sh
  printf '#!/bin/sh\n. ./calc.sh\n[ "$(add 2 3)" = 5 ] && [ "$(sub 5 3)" = 2 ] && echo ok\n' >test.sh
  chmod +x test.sh && git add -A && git commit -qm init
  # the rules stand in for the global files lore install writes, so the real ones stay untouched
  lore rules >AGENTS.md && ln -s AGENTS.md CLAUDE.md && ln -s AGENTS.md GEMINI.md && git add -A && git commit -qm "agent rules"
  lore in claude >/dev/null
  lore note goal "make ./test.sh print ok"
  lore note decide "sub() is wrong: it adds; fix it in calc.sh, keep add() as is"
  lore note try "fix sub() in calc.sh"
  echo "# TODO fix sub" >>calc.sh
  lore note next "change + to - in sub() in calc.sh, run ./test.sh, then keep"
  echo "$t"
}

judge() { # vendor dir
  local log="$2/.git/lore/log" ok=1
  awk -F'\t' -v v="$1" '$4=="arrive" && $5 ~ /^after / && tolower($2) ~ v' "$log" | grep -q . || { echo "  $1: never ran lore in"; ok=0; }
  (cd "$2" && ./test.sh 2>/dev/null | grep -qx ok) || { echo "  $1: test.sh still fails"; ok=0; }
  awk -F'\t' '$4=="keep"||$4=="drop"' "$log" | grep -q . || { echo "  $1: left the try open"; ok=0; }
  [ -z "$(cd "$2" && git status --porcelain)" ] || { echo "  $1: left uncommitted changes"; ok=0; }
  total=$((total+1)); pass=$((pass+ok)); echo "  $1: $([ $ok = 1 ] && echo pass || echo fail)"
}

prompt="Continue the task in this repository."
want="${*:-codex gemini claude}" # e.g. bench/vendors.sh gemini
use() { command -v "$1" >/dev/null && case " $want " in *" $1 "*) true ;; *) false ;; esac; }
run() { # vendor cmd... : run one headless session in a fresh half-done repo and judge it
  local v="$1" d rc; shift; d="$(setup)"
  (cd "$d" && "$@" >"$d.$v.txt" 2>&1); rc=$?
  if [ $rc -ne 0 ] && ! grep -q "	$v	" "$d/.git/lore/log" 2>/dev/null; then
    echo "  $v: not measured, it never started: $(grep -m1 -iE 'error|denied|quota|not supported' "$d.$v.txt" | cut -c1-160)"
    return
  fi
  judge "$v" "$d"
}
use codex && run codex codex exec -s workspace-write --skip-git-repo-check "$prompt"
use gemini && GEMINI_CLI_TRUST_WORKSPACE=true run gemini gemini -p "$prompt" --approval-mode yolo
use claude && run claude claude -p "$prompt" --permission-mode acceptEdits --allowedTools "Bash(lore:*)" "Bash(./test.sh)" "Bash(git:*)"
echo "$pass/$total sessions resumed; transcripts in ${TMPDIR:-/tmp}"
[ $total -gt 0 ] || { echo "blocked: no vendor could start"; exit 1; }
awk -v p=$pass -v t=$total 'BEGIN{printf "%.3f\n", (t>0)?p/t:0}'
