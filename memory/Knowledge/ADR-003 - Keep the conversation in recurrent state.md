---
date: 2026-12-31
type: adr
tags:
  - adr
  - decision
  - chat
ai-first: true
decision: Chat turns append to one state; nothing is re-evaluated or rolled back.
status: accepted
related-projects: ["[[Projects/bloody-qwen]]"]
applies-when:
  - "adding edit, undo or regenerate to chat"
  - "adding a server with prompt caching"
---

# ADR-003 - Keep the conversation in recurrent state

## For future agent

This decision explains why bloody-qwen chat cannot undo a turn. Gated-delta memories mix all past tokens, so going back needs a saved copy of the state. Made on 2026-12-31.

## Decision

Each turn feeds only its new tokens. This matches the official chat template, which keeps earlier reasoning by default.

## Consequences

- Later turns start fast.
- Regenerating or editing needs a snapshot of `State` taken before the turn. None is taken today.

Background: [[Knowledge/Qwen4-35B-A3B architecture]]. Part of [[Projects/bloody-qwen]].
