# Source Priority Policy

Status: P0 baseline

## Purpose

This document defines how Hermes Runes evidence should relate to other sources.

Hermes Runes provides governed **canonical** memory evidence. Hermes Agent performs final source comparison and judgment.

## Baseline Priority

Suggested baseline order:

1. Current user instruction / current conversation
2. Hermes Agent runtime/native memory (runtime/preference/skill cache; non-canonical)
3. Hermes Runes MD Wiki (governed canonical long-term evidence)
4. OpenViking (shared episodic experience; non-canonical; provider is replaceable)
5. Third-party RAG / third-party notes / Obsidian
6. Web/external sources

## Native Memory Role

Hermes Agent native memory may contain:

- runtime state
- temporary working context
- preferences
- operation skill cache
- recent tasks

Native memory is not canonical long-term truth.

## Hermes Runes Role

Hermes Runes MD Wiki is the primary governed personal/project long-term memory substrate.

Hermes Runes should expose:

- source path
- source status
- memory quality
- retrieval evidence
- relationship metadata
- warning signals

Hermes Runes should not silently decide final truth.

## OpenViking Role (Episodic Layer)

OpenViking is the **episodic/experience layer** between native memory/Kanban and Runes canonical memory.

- It may contain many task experiences, decisions-in-progress, and lessons; entries may decay or conflict.
- It is **evidence, not canonical truth**. When it conflicts with Runes, Runes wins and the OV entry should be marked superseded.
- It is **replaceable**: Plur previously occupied this slot; OpenViking currently implements it. A future provider (for example SAG-style wiki memory) may replace it behind the same conceptual contract: recall, remember, forget, provenance, scope, and episodic-vs-canonical separation.
- Hermes-agent profiles must not treat the OpenViking implementation name as a permanent architectural fact.

## Provider Abstraction

The episodic layer's contract is:

```text
recall(query, scope) -> evidence with provenance
remember(entry)      -> id
forget(id)           -> status
```

OpenViking's `viking_*` tools are the current adapter. Forkers may use another provider; Runes remains canonical and native memory remains profile-local.

Evaluation candidate (not adopted): SAG-Wiki (https://github.com/Zleap-AI/SAG-Wiki).

## Third-party RAG / Notes

Third-party systems such as Obsidian may be used as:

- auxiliary evidence
- explicit-use search targets
- comparison sources
- import candidates

Third-party systems should not silently override Hermes Runes canonical memory.

Hermes Runes should not silently override external notes either.

Hermes Agent compares and explains differences when necessary.

## Web / External Sources

Web/external sources are important for:

- current facts
- version-sensitive information
- public references
- latest updates

Hermes Runes should not attempt to replace live web knowledge.

## Conflict Handling

If sources conflict:

- Hermes Runes should expose the conflict
- Hermes Agent should explain the conflict
- OpenViking entries that conflict with Runes should be marked superseded, not silently deleted
- user approval may be required for memory resolution

Hermes Runes should not automatically merge conflicting memory.

## Change Log

- 2026-06-01: Initial source priority policy.
- 2026-08-14: Insert Plur slot at #4 (OPC v4.1 §4).
- 2026-12-13: Replace Plur with OpenViking as the replaceable episodic layer; Runes remains canonical.
