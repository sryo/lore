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
lore install
```
`install` adds lore's rules once to the global files Claude Code, Codex and Gemini CLI read (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`). It also adds one Codex rule, `~/.codex/rules/lore.rules`, that lets `lore` and nothing else run outside Codex's sandbox without asking, because the sandbox blocks writes to `.git`, where the notes live. From then on it works in every git repo you open, and adds nothing to any of them: no files, no hooks. The notes live inside `.git`. For Cursor, paste `lore rules` into Settings → Rules.

## Use
Agents type these; you rarely do.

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
Any agent that runs shell commands and reads global rules: Claude Code, Codex, Gemini CLI, Cursor. They all share one log on your machine, and your commits never carry it.

## Known gaps
The notes stay on the machine that wrote them. A fresh clone, on another machine or in a cloud agent, starts with none.
