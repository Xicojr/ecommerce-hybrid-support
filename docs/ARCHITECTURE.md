# Arquitetura do Projeto

## Front-End
Vamos utilizar as seguintes bibliotecas principais:
- Jinja2: Templates server-side renderizados pelo Flask
- TailwindCSS (CDN): Estilização utilitária
- HTMX: Interatividade (envio do chat, atualização da fila de tickets) sem SPA e sem etapa de build
- Alpine.js: Pequenos estados de interface (toggles, menus)

## Back-End
- Python 3.11+: Linguagem principal
- Flask: Framework web (Blueprints para `/api/v1/*` e páginas)
- Pydantic v2: Validação de payloads e schemas de saída (equivalente ao Zod da referência)
- bcrypt: Geração de salt + hash da senha dos atendentes
- Sessão assinada do Flask: Cookie HttpOnly / SameSite=Lax
- Ruff: Validação/formatação de código (lint)
- Pytest: Testes automatizados

## Inteligência Artificial (Pipeline Híbrido)
- Camada 0 — Guardrails: filtros de tamanho, abuso e prompt injection
- Camada 1 — Regras: motor de palavras-chave/regex sobre a tabela `rules`
- Camada 2 — Classificação: scikit-learn (TF-IDF + Regressão Logística) para detecção de intenção
- Camada 3 — LLM controlado: OpenAI `gpt-4o-mini` com saída estruturada e RAG restrito a fontes autorizadas
- Embeddings: OpenAI `text-embedding-3-small` + pgvector
- Escalonamento humano: criação de ticket para respostas de baixa confiança
- Fallbacks: tudo funciona sem chaves externas (store em memória e respostas extrativas)

## Banco de dados
- Supabase: PostgreSQL + extensão pgvector

## Infraestrutura
- Execução local com `flask run`
- Deploy sugerido: Render / Railway / Fly.io (Flask) + Supabase (banco)

## Diagrama do Pipeline

```mermaid
flowchart TD
    A["Mensagem do cliente"] --> G["Guardrails"]
    G -->|bloqueada| X["Resposta segura + log"]
    G --> R["Camada 1 — Regras"]
    R -->|match| RR["Resposta oficial"]
    R -->|sem match| C["Camada 2 — Classificador"]
    C -->|confiança alta| CR["Resposta pré-definida / consulta de pedido"]
    C -->|confiança baixa ou caso complexo| L["Camada 3 — LLM + RAG"]
    L -->|confiança alta e fontes| LR["Resposta contextualizada"]
    L -->|confiança baixa| H["Escalonamento humano"]
```
