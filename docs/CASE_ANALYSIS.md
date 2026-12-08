# Análise do Caso — Projeto Prático M1D1

**Avaliação de Caso de Uso de IA para Empresa Real — Atendimento ao Cliente em E-commerce (Loja Aurora)**

> Versão executiva diagramada para diretoria (5 páginas, com Executive Summary de 1 página): [`docs/EXECUTIVE_REPORT.pdf`](EXECUTIVE_REPORT.pdf).

## 1. Definição do Problema
- **Volume:** ~25.000 solicitações de suporte por mês.
- **Dúvidas mais frequentes:** *Onde está meu pedido? Posso trocar meu produto? Qual o prazo de entrega? Como funciona o reembolso?*
- **Situação atual:** atendimento 100% humano, tempo médio de resposta de **9 horas**, alto custo operacional e queda gradual na satisfação do cliente.
- **Objetivo do negócio:** reduzir tempo de resposta e custo operacional sem comprometer a qualidade nem a aderência às políticas internas.

## 2. Natureza do Problema (Framework Base)

| Categoria | Avaliação | Evidência no Caso |
|---|---|---|
| Determinístico | Parcialmente | Horários, prazos padrão, consulta de pedido por número e regras de devolução |
| Previsão (ML) | Não | O problema não é prever séries/valores, mas classificar intenção e responder |
| Linguagem / Interpretação | Sim | Forte variação linguística ("Meu pedido sumiu", "O rastreio diz entregue mas não chegou") |
| Autonomia / Agentes | Limitado | Não exige planejamento multi-etapas nem execução autônoma complexa |

**Categoria predominante:** linguagem + interpretação semântica, com parcela expressiva de casos determinísticos.

## 3. Comparação Quantitativa — Matriz de Decisão Ponderada

Escala de **1 (pior aderência)** a **5 (melhor aderência ao objetivo de negócio)**. Pesos somam **100%** e refletem as prioridades declaradas pela diretoria (custo, risco, qualidade semântica e SLA).

| # | Critério | Peso | Alternativa A: Regras | Alternativa B: Classificador ML | Alternativa C: LLM Puro | Recomendada: Sistema Híbrido |
|---:|---|---:|---:|---:|---:|---:|
| 1 | **Custo operacional recorrente** (menor custo = maior nota) | 25% | 5 (1,25) | 4 (1,00) | 2 (0,50) | **4 (1,00)** |
| 2 | **Controle de risco / alucinação** (aderência a políticas) | 20% | 5 (1,00) | 4 (0,80) | 2 (0,40) | **5 (1,00)** |
| 3 | **Adequação semântica & UX** (variação linguística) | 20% | 1 (0,20) | 3 (0,60) | 5 (1,00) | **5 (1,00)** |
| 4 | **Escalabilidade & SLA** (absorver 25k+ tickets/mês) | 15% | 3 (0,45) | 4 (0,60) | 4 (0,60) | **5 (0,75)** |
| 5 | **Explicabilidade & auditoria** (rastreabilidade) | 10% | 5 (0,50) | 3 (0,30) | 2 (0,20) | **4 (0,40)** |
| 6 | **Tempo de implementação / time-to-value** | 10% | 5 (0,50) | 3 (0,30) | 4 (0,40) | **4 (0,40)** |
| | **Score Final Ponderado (máx. 5,00)** | **100%** | **3,90** | **3,60** | **3,10** | **4,55** |

### Leitura executiva do resultado
- **Regras puras (3,90):** baratas e auditáveis, mas falham gravemente na variação linguística (nota 1 em adequação semântica), mantendo alto transbordo para humanos.
- **Classificador ML puro (3,60):** bom roteador, mas rígido para conversas abertas e dependente de rotulagem contínua.
- **LLM puro (3,10):** melhor experiência linguística isolada, porém penalizado em custo recorrente (chamada em 100% dos 25k tickets) e risco de alucinação/interpretação incorreta de políticas.
- **Sistema Híbrido (4,55 — vencedor):** captura o custo zero das regras e do classificador nos ~65–75% de casos previsíveis e reserva o LLM controlado com RAG apenas para os ~20–25% de casos com nuance semântica, com escalonamento humano para baixa confiança.

## 4. Rastreabilidade: Critérios da Matriz → KPIs no Código

Cada critério da matriz é monitorado ao vivo em [`app/services/metrics.py`](../app/services/metrics.py) (endpoint `GET /api/v1/metrics`) e exibido em [`app/templates/panel/metrics.html`](../app/templates/panel/metrics.html) (`/painel/metricas`):

| Critério da Matriz (Peso) | KPI Rastreado | Campo em `metrics.py` | Meta Operacional |
|---|---|---|---|
| Custo operacional (25%) | % de chamadas ao LLM e economia vs. "LLM em tudo" | `llm_usage_rate`, `cost.savings_percent`, `projection_monthly` | < 30% no LLM (economia > 70% em tokens) |
| Controle de risco (20%) | Taxa de escalonamento por baixa confiança / falta de fonte | `escalation_rate`, `tickets.open` / `resolved` | Zero respostas sem fonte na Camada 3 |
| Adequação semântica (20%) | Taxa de automação ponta a ponta (Regras + ML + LLM) | `automation_rate`, `layers[*].percent` | ≥ 75% resolvidos automaticamente |
| Escalabilidade & SLA (15%) | Latência média automática vs. baseline humano (9h) | `avg_auto_latency_ms`, `baseline_human_hours` | < 300 ms (Camadas 1–2) e < 3 s (Camada 3) |
| Explicabilidade & auditoria (10%) | Camada, intenção, confiança, fontes e trace por mensagem | Tabela `messages` (`layer`, `intent`, `confidence`, `sources`) | 100% das respostas auditáveis |
| Governança / segurança | Bloqueios por guardrails (prompt injection / abuso) | `blocked_rate` | 100% de bloqueio a injection + log |

### Projeção de custo de LLM para 25.000 tickets/mês (`gpt-4o-mini`)
Considerando 900 tokens de entrada e 180 de saída por chamada (`US$ 0,15 / 1M in`, `US$ 0,60 / 1M out` → ~US$ 0,000243/chamada):
- **Cenário "LLM em tudo" (100% dos tickets):** ~US$ 6,08/mês em tokens + maior latência e risco de alucinação em 100% do volume.
- **Cenário Híbrido (25% acionam a Camada 3):** ~US$ 1,52/mês em tokens (**75% de redução no consumo de LLM**), enquanto os 75% restantes respondem em < 50 ms a custo marginal zero. *(A projeção recalcula dinamicamente no painel conforme o mix real observado.)*

## 5. Arquitetura Recomendada — Sistema Híbrido
- **Camada 0 — Guardrails:** filtros de tamanho, prompt injection e linguagem ofensiva (`app/services/guardrails.py`).
- **Camada 1 — Regras:** casos determinísticos e auditáveis (`app/services/rules_engine.py`, tabela `rules`).
- **Camada 2 — Classificação:** `TF-IDF + LogisticRegression` com detecção de intenção, consulta determinística de pedidos e sinais de complexidade (`app/services/classifier.py`).
- **Camada 3 — LLM Controlado + RAG:** `gpt-4o-mini` com saída estruturada e busca restrita às fontes autorizadas (`faq`, `policy`, `operational`) via `pgvector` (`app/services/retriever.py`, `app/services/llm.py`).
- **Escalonamento Humano:** abertura automática de ticket quando confiança < threshold ou falta fonte (`app/services/escalation.py`).

## 6. Mapa de Riscos → Mitigação no Código

| Risco | Impacto | Mitigação Implementada | Onde está no Código |
|---|---|---|---|
| Hallucinations | Alto | RAG restrito + JSON Schema + validação de fontes e confiança | `services/retriever.py`, `services/llm.py` |
| Crescimento de custo | Médio | Roteamento em camadas + thresholds + contagem de tokens | `services/pipeline.py`, `services/metrics.py` |
| Interpretação incorreta de políticas | Alto | Base de conhecimento restrita e governada pelo painel | `knowledge_base`, `services/knowledge.py` |
| Perda de confiança do usuário | Médio | Escalonamento humano transparente na mesma conversa | `services/escalation.py`, `services/tickets.py` |
| Uso indevido / prompt abuse | Médio | Guardrails + bloqueio seguro + monitoramento de taxa | `services/guardrails.py`, `services/metrics.py` |

## 7. Anti-Patterns Evitados
- **Uso por hype:** decisão quantificada na matriz ponderada (4,55 vs. 3,10 do LLM puro).
- **Overengineering:** sem agentes autônomos ou planejamento multi-etapas desnecessário.
- **Ignorar custo:** maioria das interações resolvida nas Camadas 1 e 2 sem consumir tokens.
- **Ignorar risco:** cada risco mapeado possui mecanismo técnico correspondente e KPI observável.
