-- Pedidos (mock) consultados de forma determinística para "Onde está meu pedido?"
create table if not exists public.orders (
  id uuid primary key default gen_random_uuid(),
  order_number text not null unique,
  customer_name text not null,
  status text not null check (
    status in ('aguardando_pagamento', 'em_separacao', 'enviado', 'em_transito',
               'saiu_para_entrega', 'entregue', 'cancelado')
  ),
  carrier text,
  tracking_code text,
  estimated_delivery date,
  created_at timestamptz not null default now()
);

create index if not exists orders_number_idx on public.orders (order_number);
