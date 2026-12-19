# lore

How lore is built and how to work on it. Goals and how they are measured are in GOALS.md; fium rules in ~/Documents/fium/RULES.md.

This codebase is yours to shape: within a change, rework the structure rather than bolt onto it. Duplicates outside the change are named as the next change, not fixed in passing. A bug found on the way is fixed before the change is done: `fium done --bug "<what>" "<its failing test>"`.

Everything is `bin/lore`, one bash script (3.2, BSD tools, git only). The log lives in `$(git rev-parse --git-common-dir)/lore/log` and never leaves the machine; no commit carries it. Every error starts with a stable `code:` and names the next command. The rules agents follow are `RULES` inside the script; `install` puts them in each agent's global file (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`), so no repo carries them.

## Test
```bash
test/run.sh
```
A change is done when `fium done` says so: it measures every How we know row in GOALS.md where the change started and now.
