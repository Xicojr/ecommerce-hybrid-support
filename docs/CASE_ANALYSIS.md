# Análise do Caso — Projeto Prático M1D1

**Avaliação de Caso de Uso de IA para Empresa Real — Atendimento ao Cliente em E-commerce**

## 1. Problema
- ~25 mil solicitações de suporte por mês.
- Dúvidas frequentes: *Onde está meu pedido? Posso trocar meu produto? Qual o prazo de entrega? Como funciona o reembolso?*
- Atendimento 100% humano, tempo médio de resposta de **9 horas**, alto custo e queda de satisfação.
- **Objetivo:** reduzir tempo de resposta e custo operacional sem comprometer a qualidade.

## 2. Natureza do problema

| Categoria | Avaliação |
|---|---|
| Determinístico | Parcialmente |
| Previsão (ML) | Não |
| Linguagem / Interpretação | Sim |
| Autonomia / Agentes | Limitado |

Há perguntas altamente previsíveis (troca, prazo, devolução), mas com forte variação linguística
("Meu pedido sumiu", "Ainda não recebi minha entrega", "O rastreio mostra entregue, mas não chegou nada").
**Categoria predominante:** linguagem + interpretação semântica.

## 3. Alternativas

| | A — Regras | B — Classificador ML | C — LLM |
|---|---|---|---|
| Abordagem | Fluxos + palavras-chave | Classificação de intenção → respostas pré-definidas | Interpretação livre + políticas internas |
| Vantagens | Barato, previsível, auditável | Melhor semântica que regras, escalável, bom roteamento | Excelente entendimento linguístico, melhor UX |
| Riscos | Frágil a variações | Exige dados rotulados, pouco flexível | Hallucinations, custo, menor previsibilidade |
| Custo | Baixo | Médio | Médio/alto |

## 4. Critérios de decisão
1. **Previsibilidade:** muitas solicitações repetitivas → regras ainda são adequadas para parte do problema.
2. **Necessidade semântica:** ambiguidade e linguagem natural → favorece LLM.
3. **Complexidade necessária:** não há planejamento multi-etapas → agentes autônomos seriam overengineering.
4. **Volume de dados:** 25 mil tickets/mês é suficiente para ML, mas o LLM gera valor sem dataset inicial.
5. **Explicabilidade:** consistência, rastreabilidade e aderência às políticas → exige controles.

## 5. Recomendação — Sistema Híbrido
- **Camada 1 — Regras:** casos determinísticos (devolução, horário, prazos).
- **Camada 2 — Classificação:** detecta intenção e identifica casos complexos.
- **Camada 3 — LLM controlado:** só quando há necessidade semântica, usando fontes autorizadas
  (FAQ oficial, políticas internas, documentação operacional).
- **Escalonamento humano** para respostas de baixa confiança.

## 6. Mapa de riscos → como o sistema mitiga

| Risco | Impacto | Mitigação no código |
|---|---|---|
| Hallucinations | Alto | RAG restrito + validação de fontes (`services/retriever.py`, `services/llm.py`) |
| Crescimento de custo | Médio | Roteamento por camadas + thresholds + log de tokens (`services/pipeline.py`) |
| Interpretação incorreta de políticas | Alto | Base de conhecimento restrita e versionada (`knowledge_base`) |
| Perda de confiança do usuário | Médio | Escalonamento humano (`services/escalation.py`) |
| Uso indevido / prompt abuse | Médio | Guardrails + monitoramento (`services/guardrails.py`, métricas) |

## 7. Anti-patterns evitados
- **Uso por hype:** decisão guiada pela natureza do problema.
- **Overengineering:** sem agentes autônomos.
- **Ignorar custo:** a maioria das mensagens é resolvida sem chamar o LLM.
- **Ignorar risco:** riscos mapeados e tratados explicitamente.

## 8. Conclusão
A solução não é "usar IA em tudo": regras resolvem o determinístico, LLMs lidam com a complexidade
semântica e mecanismos de controle garantem segurança operacional.
