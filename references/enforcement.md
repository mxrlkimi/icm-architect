# Enforcement

A route in `AGENTS.md` is an instruction, and nothing forces the agent to follow it. In one field test, an agent ran a "search first" route in 91 of 92 runs ("Half the Tokens", Glitch Cat Club, October 2026). Most workspaces need nothing more. This file is for the rule that the owner sees skipped again and again.

Contents: When to add it · Reminders · Gates · What stays an instruction

## When to add it

Add enforcement only after the workspace has run for some weeks. Then add it for one rule at a time, the one with a record of being skipped. A hook encodes a proven habit. A hook for an untested rule makes a workspace that nags.

## Reminders: put text into the context

A reminder injects a short file at a fixed moment. Keep the file under about ten lines and make it point at its home, for example "full table in `CONTEXT.md`". A reminder that copies a large file taxes every prompt.

Claude Code example, in `.claude/settings.json` (as of December 2026):

```json
{
  "hooks": {
    "SessionStart": [
      { "hooks": [ { "type": "command", "command": "cat _meta/briefing.md" } ] }
    ]
  }
}
```

`UserPromptSubmit` takes the same shape and fires on every prompt. Other agents have their own startup or per-message hook. Read that agent's documentation for the exact syntax, and record it here with its date.

## Gates: block the action

A gate checks an action and rejects it with a message. Each gate adds friction to every session, so the rejection message must say exactly how to comply.

The most portable gate is a git pre-commit hook, because it works with any agent. In `.git/hooks/pre-commit`:

```sh
#!/bin/sh
python -I _tools/links.py || exit 1
```

This stops a commit that leaves a broken link or a missing contract input. An agent-specific gate (Claude Code `PreToolUse`, for example) can block a single tool call instead.

## What stays an instruction

- Judgement work stays an instruction: which record a note belongs to, what is worth logging, what a check found. A hook can remind the agent about it, but it cannot do it.
- The capture rule ("a session ends with a line in the record's `log.md`") lives in `AGENTS.md`, not in a gate.
