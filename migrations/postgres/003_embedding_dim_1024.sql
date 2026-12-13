-- Reuse the local bge-m3 (1024-d) embedding engine instead of the upstream
-- bge-base-en-v1.5 (768-d) default. Existing embeddings are NULL at migration
-- time, so the type change is a metadata-only operation.
ALTER TABLE public.chunks
  ALTER COLUMN embedding TYPE vector(1024);
