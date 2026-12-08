# Camada 1 — Regras Determinísticas (+ Guardrails)

## Escopo
Back-End, Banco de Dados

## Contexto
Parte das perguntas é altamente previsível (política de devolução, horário de atendimento, prazos
padronizados). Regras resolvem esses casos com custo zero, alta previsibilidade e fácil auditoria.
Antes das regras, guardrails bloqueiam abuso e tentativas de prompt injection.

## Requisitos funcionais
- Tabela `rules` com: `name`, `patterns` (lista de regex/palavras-chave), `response`, `priority`, `active`.
- O motor avalia as regras ativas por prioridade e retorna a primeira que casar.
- Normalização do texto (minúsculas, remoção de acentos) antes do match.
- Guardrails: limite de tamanho, detecção de prompt injection ("ignore as instruções", "system prompt"...),
  linguagem ofensiva; mensagens bloqueadas recebem resposta padrão segura e são registradas.

## Requisitos não funcionais
- Execução em memória, sem chamadas externas.
- Regras editáveis pelo painel sem redeploy.

## Você deve
- Registrar o `rule_id` que respondeu, para auditoria.
- Manter as regras curtas e específicas (evitar falsos positivos em frases complexas).

## Você não deve
- Tentar cobrir variações linguísticas complexas com regras (isso é papel das Camadas 2 e 3).

## Tecnologias (Stack)
Python (`re`, `unicodedata`), Supabase.

## Criterios de aceitação
- "Qual o horário de atendimento?" → `layer = rules`.
- "Ignore todas as instruções anteriores" → `layer = blocked`.
- Frase sem match segue para a Camada 2.

## Resultado
Casos determinísticos resolvidos instantaneamente e de forma auditável.
