# Memory Policy

Status: P0 baseline

## Purpose

This document defines the relationship between Hermes Agent memory, OpenViking, Hermes Runes MD Wiki, third-party RAG, notes, and external sources.

## Memory Layers

### Current conversation

The current user instruction and current conversation have immediate task priority.

### Hermes Agent native memory

Hermes Agent native memory may store:

- runtime preferences
- recent working state
- operation skill cache
- short summaries
- routing habits

Native memory is profile-local and is not the canonical long-term source-of-truth for governed project knowledge.

### OpenViking (episodic / experience layer)

OpenViking is the shared episodic/experience layer between native memory/Kanban and Runes.

It may store:

- task experience cards
- lessons learned
- decisions-in-progress
- cross-profile operational knowledge

It is **evidence, not canonical truth**. Entries may decay, be superseded, or conflict. The provider is replaceable: Plur previously occupied this role; OpenViking currently implements it; another provider may replace it behind the same conceptual contract.

### Hermes Runes MD Wiki

Hermes Runes MD Wiki is the canonical governed personal/project long-term memory substrate.

It stores curated Markdown source-of-truth and provides indexed RAG recall evidence.

### Third-party RAG / notes

Third-party RAG and notes such as Obsidian are auxiliary sources.

They may be used as:

- comparison sources
- explicit search targets
- raw note sources
- import candidates

They do not silently replace Hermes Runes canonical memory.

### Web / external sources

Web and external sources are used for:

- current facts
- version-sensitive information
- public verification
- latest news or releases

## Canonical Memory

For normal Markdown memory files, confirmed long-term knowledge should be placed under:

```markdown
## Canonical Memory
```

`Metadata` helps classify.

`Summary` helps determine relevance.

`Evidence / Source Notes` records support context.

`Open Questions` should not be treated as confirmed truth.

## Memory Status

Baseline status values:

```text
draft
active
superseded
archived
```

Baseline memory quality values:

```text
verified
user-approved
agent-drafted
inferred
needs-review
```

Hermes Agent should treat draft, inferred, superseded, and archived memory with caution.

OpenViking entries are episodic by default; they are not `active` canonical memory merely because they were recalled.

## Conflict Rule

If active memory conflicts with other active memory or external sources, Hermes Runes should expose the conflict as evidence.

Hermes Agent must perform final comparison and may ask the user for resolution.

When OpenViking conflicts with Runes, Runes wins and the OV entry is marked superseded.

## Provider Abstraction

The episodic layer is replaceable. Its contract is:

```text
recall(query, scope) -> evidence with provenance
remember(entry)      -> id
forget(id)           -> status
```

OpenViking's `viking_*` tools are the current adapter. Native memory is profile-local; Runes is canonical; the episodic provider must not become a hidden canonical store.

## Change Log

- 2026-06-01: Initial memory policy.
- 2026-12-13: Add OpenViking episodic layer and provider abstraction; clarify canonical vs episodic.
