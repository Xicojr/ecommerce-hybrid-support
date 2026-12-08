-- Conversas e mensagens com rastreabilidade completa do pipeline híbrido
create table if not exists public.conversations (
  id uuid primary key default gen_random_uuid(),
  status text not null default 'bot' check (status in ('bot', 'escalated', 'resolved')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.messages (
  id uuid primary key default gen_random_uuid(),
  conversation_id uuid not null references public.conversations (id) on delete cascade,
  role text not null check (role in ('user', 'assistant', 'agent')),
  content text not null,
  layer text check (layer in ('blocked', 'rules', 'classifier', 'llm', 'human')),
  intent text,
  confidence numeric(5, 4),
  sources jsonb not null default '[]'::jsonb,
  tokens_in int not null default 0,
  tokens_out int not null default 0,
  latency_ms int not null default 0,
  created_at timestamptz not null default now()
);

create index if not exists messages_conversation_idx on public.messages (conversation_id, created_at);
create index if not exists messages_layer_idx on public.messages (layer);
