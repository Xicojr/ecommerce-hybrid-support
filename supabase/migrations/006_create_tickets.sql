-- Escalonamento humano: tickets para casos de baixa confiança
create table if not exists public.tickets (
  id uuid primary key default gen_random_uuid(),
  conversation_id uuid not null references public.conversations (id) on delete cascade,
  reason text not null,
  intent text,
  status text not null default 'open' check (status in ('open', 'in_progress', 'resolved')),
  assigned_to uuid references public.accounts (id),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- No máximo um ticket não resolvido por conversa
create unique index if not exists tickets_one_open_per_conversation
  on public.tickets (conversation_id)
  where status <> 'resolved';

create index if not exists tickets_status_idx on public.tickets (status, created_at);
