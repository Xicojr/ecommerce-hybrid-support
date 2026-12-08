# Assistente Híbrido de Atendimento ao Cliente (E-commerce)

Projeto prático desenvolvido no **Módulo 1 — Disciplina 1 (M1D1)** da **Pós-Graduação em Engenharia de IA**: *Avaliação de Caso de Uso de IA para Empresa Real — Atendimento ao Cliente em E-commerce*.

A solução traduz em código a recomendação executiva do estudo de caso: em vez de "usar IA em tudo" (hype / overengineering / alto custo), o sistema combina **regras determinísticas**, **classificação de intenção por Machine Learning**, **LLM controlado com RAG** e **escalonamento humano** — com rastreabilidade completa de cada decisão.

---

## 🎯 Sobre o Projeto

Uma operação fictícia de e-commerce (**Loja Aurora**) que recebe ~25 mil solicitações de suporte por mês precisa reduzir tempo de resposta (9h → instantâneo) e custo operacional sem comprometer qualidade nem aderência às políticas internas.

### 🏗️ Arquitetura do Pipeline Híbrido

```mermaid
flowchart TD
    A["Mensagem do cliente"] --> G["Camada 0 · Guardrails"]
    G -->|prompt injection / abuso| X["Resposta segura + log"]
    G -->|cliente insatisfeito| H["Escalonamento humano (ticket)"]
    G --> R["Camada 1 · Regras determinísticas"]
    R -->|match| RR["Resposta oficial (custo zero)"]
    R -->|sem match| C["Camada 2 · Classificador ML"]
    C -->|confiança alta, sem nuance| CR["Resposta pré-definida / consulta de pedido"]
    C -->|baixa confiança ou caso complexo| L["Camada 3 · LLM controlado + RAG"]
    L --> V["Validação: confiança + fontes citadas"]
    V -->|aprovado| LR["Resposta contextualizada com fontes"]
    V -->|reprovado / erro| H
```

### 🌟 Funcionalidades Principais

1. **🛡️ Guardrails (Camada 0):** bloqueia tentativas de *prompt injection* e excesso de tamanho; encaminha linguagem ofensiva diretamente para um atendente humano.
2. **⚡ Motor de Regras Determinísticas (Camada 1):** resolve perguntas altamente previsíveis (horário, política de devolução, frete grátis, formas de pagamento) com custo zero e auditoria por `rule_id`. Editável pelo painel sem redeploy.
3. **🎯 Classificador de Intenção (Camada 2 — scikit-learn):** pipeline `TF-IDF (word + char n-grams) + Regressão Logística` treinado sobre 7 classes (`entrega`, `rastreio`, `troca`, `reembolso`, `pagamento`, `cancelamento`, `outro`). Detecta números de pedido (ex.: `10231`–`10236`) para consulta determinística e identifica sinais de complexidade (ex.: *"rastreio diz entregue mas não chegou"*) que exigem a Camada 3.
4. **🧠 LLM Controlado com RAG (Camada 3):** acionado apenas quando há necessidade semântica. Recupera trechos apenas das fontes autorizadas (`faq`, `policy`, `operational`) via **pgvector** no Supabase (ou busca lexical TF-IDF em modo local), usa **OpenAI `gpt-4o-mini`** com saída estruturada (JSON Schema) e valida confiança + citação de fontes antes de responder.
5. **🤝 Escalonamento Humano & Painel do Atendente:** cria tickets automaticamente para respostas de baixa confiança ou pedido explícito de humano. Atendentes autenticados (bcrypt + sessão assinada `HttpOnly`) respondem na mesma conversa.
6. **📊 Métricas de Negócio:** distribuição e latência por camada, taxa de automação, taxa de escalonamento, tokens consumidos e economia estimada frente ao cenário *"LLM em tudo"*.

---

## 🚀 Tecnologias Utilizadas

- **Back-End:** Python 3.11+, Flask (Blueprints), Pydantic v2, bcrypt
- **Front-End:** Jinja2, Tailwind CSS (CDN), HTMX, Alpine.js
- **Machine Learning & IA:** scikit-learn (`TfidfVectorizer` + `LogisticRegression`), OpenAI (`gpt-4o-mini` + `text-embedding-3-small`)
- **Banco de Dados:** Supabase (PostgreSQL + extensão `pgvector`), com **In-Memory Store fallback** automático para desenvolvimento e testes
- **Qualidade:** pytest e Ruff

---

## 📁 Estrutura do Repositório

```text
├── docs/
│   ├── ARCHITECTURE.md               # Stack e arquitetura
│   └── CASE_ANALYSIS.md              # Síntese do estudo de caso (M1D1)
├── specs/                            # Especificações funcionais por módulo
│   ├── _template.md
│   ├── chat.md  ├── rules-layer.md  ├── classifier.md
│   ├── llm-rag.md  ├── escalation.md  └── dashboard.md
├── supabase/migrations/
│   ├── 001_create_accounts.sql
│   ├── 002_create_knowledge_base.sql # + pgvector e RPC match_knowledge
│   ├── 003_create_rules.sql
│   ├── 004_create_orders.sql
│   ├── 005_create_conversations_messages.sql
│   ├── 006_create_tickets.sql
│   └── 900_seed.sql
├── data/
│   ├── intents_dataset.csv           # Dataset rotulado (175 exemplos, 7 classes)
│   └── knowledge/*.md                # Fontes autorizadas da Loja Aurora
├── scripts/
│   ├── generate_seed_sql.py          # Gera 900_seed.sql a partir de app/seed.py
│   ├── bootstrap_supabase.py         # Popula knowledge_base + embeddings + atendente
│   └── evaluate_classifier.py        # Validação cruzada 5-fold do classificador
├── app/
│   ├── __init__.py                   # create_app()
│   ├── config.py                     # Leitura de .env e detecção de fallbacks
│   ├── schemas.py                    # Validação Pydantic v2
│   ├── seed.py                       # Dados iniciais compartilhados
│   ├── api/v1.py                     # Endpoints REST (/api/v1/*)
│   ├── web.py                        # Páginas HTML + HTMX
│   ├── repositories/                 # Store abstrato, MemoryStore e SupabaseStore
│   ├── services/                     # pipeline, guardrails, rules, classifier, retriever, llm, escalation, metrics, auth, knowledge, tickets
│   └── templates/                    # Jinja2 (chat, login, tickets, métricas, conhecimento)
├── tests/                            # Suíte pytest (24 testes)
├── pyproject.toml
└── run.py
```

---

## 🔌 Endpoints da API (`/api/v1`)

| Método | Endpoint | Descrição | Auth |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Status da aplicação e modo ativo (`in-memory` / `production`) | Não |
| `POST` | `/api/v1/chat` | Processa mensagem no pipeline híbrido | Não |
| `GET` | `/api/v1/conversations/:id` | Histórico completo de uma conversa | Não |
| `POST` | `/api/v1/sign-in` | Login do atendente (emite cookie de sessão `HttpOnly`) | Não |
| `POST` | `/api/v1/auth/sign-out` | Encerra a sessão | Não |
| `GET` | `/api/v1/auth/me` | Retorna o atendente autenticado | Sim |
| `GET` | `/api/v1/tickets` | Lista tickets escalonados (`?status=open\|in_progress\|resolved`) | Sim |
| `GET` | `/api/v1/tickets/:id` | Detalhes do ticket e histórico da conversa | Sim |
| `POST` | `/api/v1/tickets/:id/reply` | Envia resposta humana na conversa | Sim |
| `PATCH` | `/api/v1/tickets/:id` | Atualiza o status do ticket | Sim |
| `GET` | `/api/v1/metrics` | Métricas por camada, latência, tokens e economia | Sim |
| `GET` / `POST` | `/api/v1/knowledge` | Lista ou cria documento autorizado na base | Sim |
| `PATCH` | `/api/v1/knowledge/:id` | Atualiza ou ativa/desativa documento | Sim |
| `POST` | `/api/v1/knowledge/reindex` | Recalcula embeddings (`pgvector`) | Sim |
| `GET` / `POST` | `/api/v1/rules` | Lista ou cria regra determinística (Camada 1) | Sim |
| `PATCH` | `/api/v1/rules/:id` | Atualiza ou ativa/desativa regra | Sim |

---

## 🛠️ Como Executar Localmente

### 1. Instalar dependências

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2. Configurar variáveis de ambiente (Opcional)

```bash
cp .env.example .env
```

> **Modo Resiliente:** Sem configurar `SUPABASE_*` ou `OPENAI_API_KEY`, o sistema roda imediatamente em modo local usando o store em memória, busca lexical TF-IDF e fallback extrativo — ideal para desenvolvimento, demonstração e testes.

### 3. Iniciar a aplicação

```bash
flask --app run run --debug
```

Acesse no navegador:
- **Chat do Cliente:** http://127.0.0.1:5000/
- **Painel do Atendente:** http://127.0.0.1:5000/painel/login
  - Credenciais padrão em modo memória: `atendente@loja-aurora.com` / `aurora123`
- **Métricas:** http://127.0.0.1:5000/painel/metricas
- **Base de Conhecimento & Regras:** http://127.0.0.1:5000/painel/conhecimento

### 4. (Opcional) Conectar ao Supabase

1. Execute os arquivos `supabase/migrations/001_*.sql` até `006_*.sql` e `900_seed.sql` no SQL Editor do seu projeto Supabase.
2. Preencha `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` e `OPENAI_API_KEY` no `.env`.
3. Carregue a base de conhecimento com embeddings e o atendente padrão:

```bash
python scripts/bootstrap_supabase.py
```

---

## 🧪 Testes, Avaliação do Classificador e Lint

```bash
# Suíte automatizada (24 testes)
pytest

# Validação cruzada 5-fold do classificador de intenção
python scripts/evaluate_classifier.py

# Lint e formatação com Ruff
ruff check .
ruff format --check .
```
