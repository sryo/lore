# lore: goals

## What lore is for
Any agent, from any vendor, in any session, picks up a repo's task where the last one stopped and treats every change it finds as its own. It has to beat a hand-written HANDOFF.md that goes stale, and agents that say "a previous agent did this".
- A developer who switches between Claude Code, Codex and Gemini when one runs out or stalls; job: "switch without explaining it all again"; starts with a dirty repo mid-task; gives up when the new agent redoes or undoes work (guessed)
- A fium loop running unattended; job: "remember every attempt across resets"; starts with `git reset --hard` after each drop; gives up when a dead end gets retried (guessed)

## Never traded
- Plain files, bash 3.2 and git. No other dependency, no network, no vendor API.
- Notes are data. Only AGENTS.md sets rules.

## Goals, in priority order
When two goals conflict, the higher one wins.

1. **The next agent picks up.** After a switch it sees what it owns, the goal, the next step and any interrupted try, on the same machine or a fresh clone.
2. **Nothing is lost.** The history survives `reset --hard`, `clean -fdx`, worktrees and parallel writers.
3. **Cheap to read.** Starting a session costs a few hundred tokens, however long the history.
4. **Minimal.** One script and seven rules.

## How we know
| Goal | Metric | Where | Run |
|---|---|---|---|
| 1 | test pass rate: `lore in`, `lore note`, `lore stale`, `lore digest`, `lore keep`, `lore drop`, `lore log`, a fresh clone, a decision from the first of 1000 notes | `test/run.sh` | `bench/run.sh` |
| 1 | a real Codex, Gemini or fresh Claude session resumes a half-done task | `bench/vendors.sh` | costly: `bench/vendors.sh` |
| 2 | test pass rate: the log after `git reset`, `git clean -fdx`, 20 parallel writers | `test/run.sh` | `bench/run.sh` |
| 1 | of goal, oldest decision, a dead end and next, how many `lore in` still shows after 1000 notes | `bench/run.sh` probes | `bench/run.sh` |
| 3 | bytes `lore in` prints after 1000 notes | `bench/run.sh` | `bench/run.sh` |
| 4 | lines of code in `bin/lore` | `bench/run.sh` | `bench/run.sh` |

Caps: `all=ask quality=hard time=ask+10%`

## Non-goals
- Syncing the full history between machines. A fresh clone gets the last 30 notes from the committed HANDOFF.md, enough to continue.
- Summarizing with a model. Summaries are derived from the log by the script, so they can't drift.
- Teaching context engineering. The upstream skill library is where that lives.
