-- Seed gerado por scripts/generate_seed_sql.py — não edite manualmente.
-- A base de conhecimento (com embeddings) é carregada por scripts/bootstrap_supabase.py

insert into public.rules (name, patterns, response, action, priority) values
  ('falar_com_humano', array['\bfalar com (um |uma |o |a )?(atendente|humano|pessoa|alguem)\b', '\b(quero|preciso de|chama) (um |uma |o )?atendente\b', '\batendimento humano\b']::text[], 'Claro! Vou transferir você para um de nossos atendentes. Ele dará continuidade por aqui mesmo, neste chat.', 'escalate', 5),
  ('saudacao', array['^(oi|ola|bom dia|boa tarde|boa noite|e ai|opa)( tudo bem)?$']::text[], 'Olá! Sou o assistente virtual da Loja Aurora. Posso ajudar com pedidos, entregas, trocas, reembolsos, pagamentos e cancelamentos. Como posso ajudar?', 'reply', 10),
  ('agradecimento', array['^(muito )?(obrigad[oa]|valeu|agradeco)( pela ajuda)?$']::text[], 'Por nada! Se precisar de mais alguma coisa, é só chamar. 😊', 'reply', 10),
  ('horario_atendimento', array['\bhorario (de )?(atendimento|funcionamento)\b', '\bque horas (voces )?(abrem|atendem|funcionam|fecham)\b']::text[], 'Nosso atendimento humano funciona de segunda a sexta, das 8h às 20h, e aos sábados, das 9h às 14h (horário de Brasília). Este assistente virtual responde 24 horas por dia.', 'reply', 20),
  ('politica_devolucao', array['\b(politica|regras?) de (trocas?|devolucao|devolucoes)\b', '\bqual (e )?o prazo (para|de) (troca|trocar|devolucao|devolver)\b']::text[], 'Você pode trocar qualquer produto em até 30 dias após o recebimento (sem uso, com etiqueta e embalagem original), e a primeira troca tem frete grátis. Para desistir da compra, o prazo é de 7 dias, com reembolso integral. Solicite em Minha Conta > Pedidos > Solicitar troca.', 'reply', 30),
  ('prazo_entrega_padrao', array['^qual (e )?o prazo de entrega$', '^qual (e )?o prazo de entrega de voces$']::text[], 'O prazo conta a partir da confirmação do pagamento: capitais e regiões metropolitanas de 3 a 5 dias úteis, demais localidades de 5 a 10 dias úteis e região Norte/áreas rurais até 15 dias úteis. O prazo exato para o seu CEP aparece no carrinho.', 'reply', 30),
  ('frete_gratis', array['\bfrete gratis\b']::text[], 'O frete é grátis em compras acima de R$ 299,00 para Sul e Sudeste e acima de R$ 399,00 para as demais regiões. O desconto é aplicado automaticamente no carrinho.', 'reply', 40),
  ('formas_pagamento', array['\bformas? de pagamento\b', '\bem quantas vezes (posso |da para )?parcelar\b']::text[], 'Aceitamos cartão de crédito (em até 10x sem juros, parcela mínima de R$ 30,00), Pix (com 5% de desconto) e boleto bancário (vencimento em 3 dias úteis).', 'reply', 40)
on conflict (name) do update set patterns = excluded.patterns, response = excluded.response, action = excluded.action, priority = excluded.priority;

insert into public.orders (order_number, customer_name, status, carrier, tracking_code, estimated_delivery) values
  ('10231', 'Ana Souza', 'em_transito', 'Correios', 'BR123456789BR', '2026-12-10'),
  ('10232', 'Bruno Lima', 'em_separacao', null, null, '2026-12-14'),
  ('10233', 'Carla Mendes', 'entregue', 'Loggi', 'LGI000123', '2026-12-04'),
  ('10234', 'Diego Alves', 'saiu_para_entrega', 'Jadlog', 'JD998877', '2026-12-08'),
  ('10235', 'Elisa Rocha', 'aguardando_pagamento', null, null, null),
  ('10236', 'Felipe Costa', 'cancelado', null, null, null)
on conflict (order_number) do nothing;
