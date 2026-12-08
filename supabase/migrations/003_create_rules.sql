-- Camada 1: regras determinísticas (padrões regex aplicados ao texto normalizado)
create table if not exists public.rules (
  id uuid primary key default gen_random_uuid(),
  name text not null unique,
  patterns text[] not null,
  response text not null,
  action text not null default 'reply' check (action in ('reply', 'escalate')),
  priority int not null default 100,
  active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists rules_active_priority_idx on public.rules (active, priority);
