-- Base de conhecimento restrita (fontes autorizadas) usada pelo RAG da Camada 3
create extension if not exists vector;

create table if not exists public.knowledge_base (
  id uuid primary key default gen_random_uuid(),
  source_type text not null check (source_type in ('faq', 'policy', 'operational')),
  title text not null,
  content text not null,
  embedding vector(1536),
  active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists knowledge_base_embedding_idx
  on public.knowledge_base using hnsw (embedding vector_cosine_ops);

-- Busca por similaridade de cosseno somente em documentos ativos
create or replace function public.match_knowledge(
  query_embedding vector(1536),
  match_count int default 4
)
returns table (
  id uuid,
  source_type text,
  title text,
  content text,
  similarity float
)
language sql stable
as $$
  select
    kb.id,
    kb.source_type,
    kb.title,
    kb.content,
    1 - (kb.embedding <=> query_embedding) as similarity
  from public.knowledge_base kb
  where kb.active and kb.embedding is not null
  order by kb.embedding <=> query_embedding
  limit match_count;
$$;
