# Lessons — PostgreSQL 18 + bge-m3 1024-d cutover (2026-12-13)

This is an operational lesson from a self-hosted Runes deployment, not a change to the governed
wiki. Canonical knowledge still goes through the forge/approval flow.

## 1. PostgreSQL 18 changed the volume contract

The `pgvector/pgvector:0.8.7-pg18-trixie` container does **not** accept the old
`/var/lib/postgresql/data` mount. With that mount the container exits with:

```text
in 18+, these Docker images are configured to store database data in a format
which is compatible with pg_ctlcluster (major-version-specific directory names)
...
there appears to be PostgreSQL data in: /var/lib/postgresql/data
```

and then restart-loops. The fix is to mount the parent:

```yaml
volumes:
  - runes-memory-pgdata:/var/lib/postgresql
```

The actual data lands under `/var/lib/postgresql/18/docker`. This is a **volume-path** change,
not an image-tag change; an empty volume created with the old mount will keep failing until it is
removed/recreated.

## 2. Keep the DB name independent of the memory provider

The old shared name (`hermes-memory-postgres`) was removed when the previous memory provider was
retired, which also removed Runes' backing DB. Use a dedicated name (`runes-memory-postgres`) and
separate compose/volume; do not share the OpenViking data store.

## 3. `vector(N)` is part of the embedding-model contract

The upstream schema used `embedding vector(768)` and `BAAI/bge-base-en-v1.5` (768-d). The local
embedding service is `llama-vk-m3` (bge-m3, **1024-d**); storing its output in a 768-d column fails.

The cutover added:

```sql
ALTER TABLE public.chunks
  ALTER COLUMN embedding TYPE vector(1024);
```

This was safe because all embeddings were NULL at migration time. In general, changing vector
dimensions requires re-embedding every row; `ALTER TYPE` is not a data migration.

## 4. Prefer an HTTP embedding adapter when a local engine exists

Rather than installing a second Python/torch model, add a small provider:

- `HERMES_EMBEDDING_BACKEND=http`
- `HERMES_EMBEDDING_BASE_URL=http://127.0.0.1:1934/v1`
- `HERMES_EMBEDDING_MODEL=/models/bge-m3-q8_0.gguf`
- `HERMES_EMBEDDING_DIM=1024`

The adapter must normalize vectors and validate dimensions; llama.cpp's `/v1/embeddings` returns
normalized 1024-d vectors. Keep the sentence-transformers path available for forks that stay on
768-d, but the **defaults must match the schema** (1024/http in this fork).

## 5. Verification that matters

- migrations table contains `003_embedding_dim_1024.sql`
- `vector_dims(embedding)` min/max = 1024
- coverage: 49 documents / 371 chunks, 371 embedded
- `bin/hermes-memory-smoke`: FTS + M5.2 PASS; M10/M20.4 fixture SKIP is not a failure
- `vector_search.py` and `hybrid_search.py`: non-empty results with the bge-m3 model id

## 6. Migration hygiene

`bin/hermes-backend-check` and `bin/hermes-memory-migrate` defaulted to the old stack name. Update
all tool defaults, not just compose. The importer `.env` is loaded **after** the shell environment,
so an old `HERMES_MEMORY_DATABASE_URL` in `.env` can silently override a correct exported URL.
