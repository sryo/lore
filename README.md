<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo/lore-wide-dark.svg">
    <img alt="lore" src="docs/logo/lore-wide-light.svg" width="100%">
  </picture>
</h1>

lore lets you switch coding agents mid-task, Claude to Codex to Gemini, or just start a new session, and the next one picks up exactly where the last one stopped. It knows what was being tried, what was decided, what's next, and that every change in the repo is now its own to finish.

## Install
```bash
git clone https://github.com/sryo/lore ~/lore && ln -s ~/lore/bin/lore /usr/local/bin/lore
cd your-repo && lore install
```
`install` adds the rules to your `AGENTS.md`, links `CLAUDE.md` and `GEMINI.md` to it, puts the script in `.lore/` so it travels with the repo, and adds two git hooks. Every agent that reads `AGENTS.md` now follows them.

## Use
Agents type these, as `.lore/lore …`; you rarely do.

| Command | What it does |
|---|---|
| `lore in claude` | Starts a session: what you own now, the goal, the next step, an interrupted try, recent notes |
| `lore note try "cache the parser"` | Says what you're about to do, before doing it |
| `lore note decide\|dead\|did\|goal\|next "…"` | Keeps a decision, a dead end, progress, the goal or the next step |
| `lore note learn "… see src/x.c:42"` | Keeps a lesson, with its proof: a SHA, a file:line or a command |
| `lore stale 3f9aac0 "we moved to awk"` | Retires a note that no longer holds; the log keeps it |
| `lore digest` | Lists notes that scrolled out of view, so their lessons get written before they're forgotten |
| `lore keep "parser 30% faster"` | Keeps the change and commits it |
| `lore drop "slower, cache misses"` | Throws the change away, keeps why |
| `lore log` | The whole history |

Decisions, dead ends and lessons stay on screen however old they get, each with how many commits ago it was written and a flag when a file or commit it cites is gone. The rest scrolls away, and `lore in` asks for a digest before it does.

The history survives a hard reset, so it fits try, measure, keep-or-drop loops like [fium](https://github.com/sryo/fium)'s: every attempt and why it was dropped stays on record, and no agent retries a dead end blind. fium's learn step reads lore's dead ends too, from every vendor, beside Claude's transcripts.

## Works with
Any agent that reads `AGENTS.md` and runs shell commands: Claude Code, Codex, Gemini CLI, Cursor. Each commit carries `.lore/HANDOFF.md`, so a fresh clone or a cloud agent starts from the same place.

## Known gaps
A fresh clone or a cloud agent sees the goal, the next step, every decision, dead end and lesson, and the latest 30 notes. Older progress notes stay on the machine that wrote them.
