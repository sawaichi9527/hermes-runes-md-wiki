# OPC / opencode-researcher

**Role:** Cloud-only large-scale research MoA; research-advisory output

**Access boundary (runes):**
- Reads/retrieval: through runes-holder; no direct wiki mutation.
- Governed writes: only via runes-holder with secretary-mediated user approval; audit jsonl must record it (D22/D16).

**Namespace purpose:** per-role governed canonical knowledge for the OPC 8-profile set (v4.1).

**Memory boundary:**
- Hermes native memory: profile-local; not canonical.
- OpenViking: shared episodic/experience layer; evidence, not canonical; provider replaceable.
- Hermes Runes: canonical governed KB; only through runes-holder + human approval.

**Workflow:** coordinator dispatch-and-exit P（任務派發）/W（工作執行）/M（合併驗收）; workers complete with artifacts (or block), never poll or silently exit. Failure recovery uses R（故障恢復）.
