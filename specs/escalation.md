# Escalonamento Humano

## Escopo
Front-End, Back-End, Banco de Dados

## Contexto
Para preservar a confiança do cliente, respostas de baixa confiança não são enviadas: o caso é
encaminhado a um atendente humano com todo o contexto.

## Requisitos funcionais
- Tabela `tickets`: `conversation_id`, `reason`, `intent`, `status` (`open`, `in_progress`, `resolved`),
  `assigned_to`, timestamps.
- Escalonar quando: confiança do LLM < `LLM_CONFIDENCE_THRESHOLD`, LLM sem fontes, erro/timeout do LLM,
  cliente pede explicitamente um humano.
- Endpoints (autenticados): `GET /api/v1/tickets`, `GET /api/v1/tickets/<id>`,
  `POST /api/v1/tickets/<id>/reply`, `PATCH /api/v1/tickets/<id>` (status).
- Resposta do atendente é gravada na conversa com `layer = human`.
- Autenticação de atendentes: `POST /api/v1/sign-in`, `POST /api/v1/auth/sign-out`, `GET /api/v1/auth/me`.

## Requisitos não funcionais
- Senhas com bcrypt; sessão em cookie HttpOnly assinado.
- Não criar ticket duplicado para a mesma conversa enquanto houver um aberto.

## Você deve
- Informar ao cliente que um atendente dará continuidade.

## Você não deve
- Permitir acesso aos tickets sem autenticação (retornar 401).

## Tecnologias (Stack)
Flask, bcrypt, Supabase, HTMX.

## Criterios de aceitação
- Mensagem "quero falar com um atendente" → ticket criado.
- `GET /api/v1/tickets` sem sessão → 401.
- Resposta do atendente aparece no histórico do cliente.

## Resultado
Nenhum cliente fica sem resposta confiável.
