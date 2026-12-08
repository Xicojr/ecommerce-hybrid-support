# Chat do Cliente

## Escopo
Front-End, Back-End, Banco de Dados

## Contexto
O cliente precisa de respostas instantâneas para dúvidas recorrentes (pedido, troca, prazo, reembolso).
O chat é a porta de entrada do pipeline híbrido e deve deixar transparente qual camada respondeu.

## Requisitos funcionais
- Página `/` com interface de chat (histórico + campo de mensagem).
- Endpoint `POST /api/v1/chat` recebendo `{ conversation_id?, message }`.
- Criar conversa automaticamente na primeira mensagem e retornar `conversation_id`.
- Resposta com `{ conversation_id, reply, layer, intent, confidence, sources, escalated, ticket_id? }`.
- Exibir selo da camada que respondeu: Regra, Classificador, IA, Humano ou Bloqueado.
- Exibir fontes consultadas quando a resposta vier da Camada 3.
- Quando escalonado, informar o cliente que um atendente humano dará continuidade.
- Endpoint `GET /api/v1/conversations/<id>` para recuperar o histórico.

## Requisitos não funcionais
- Resposta das Camadas 1 e 2 em menos de 300 ms (sem chamada externa).
- Persistir cada mensagem com `layer`, `intent`, `confidence`, `tokens` e `latency_ms`.
- Interface responsiva e acessível (WCAG AA).

## Você deve
- Validar o payload com Pydantic (mensagem entre 1 e 1000 caracteres).
- Funcionar sem Supabase/OpenAI usando os fallbacks.

## Você não deve
- Expor stack traces ou prompts internos ao cliente.
- Exigir login do cliente para conversar.

## Tecnologias (Stack)
Flask, Jinja2, HTMX, TailwindCSS, Pydantic, Supabase.

## Criterios de aceitação
- `POST /api/v1/chat` com mensagem válida retorna 200 e `layer` preenchido.
- Mensagem vazia retorna 400.
- Histórico da conversa é recuperável pelo `conversation_id`.

## Resultado
Cliente conversa com o assistente e recebe resposta imediata, com rastreabilidade da camada.
