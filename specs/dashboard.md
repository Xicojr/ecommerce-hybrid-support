# Painel do Atendente, Métricas e Base de Conhecimento

## Escopo
Front-End, Back-End, Banco de Dados

## Contexto
A justificativa de negócio (redução de custo, velocidade, qualidade, escalabilidade) precisa ser
mensurável. O painel dá visibilidade da operação e controle das fontes autorizadas.

## Requisitos funcionais
- `/painel/login`: login do atendente.
- `/painel`: fila de tickets (filtro por status), visualização da conversa e resposta.
- `/painel/metricas` (`GET /api/v1/metrics`):
  - total de mensagens e % resolvido por camada (regras, classificador, LLM, humano, bloqueado);
  - taxa de escalonamento;
  - latência média por camada;
  - tokens consumidos e custo estimado do LLM;
  - comparativo de custo vs. cenário "LLM em tudo" (economia gerada pelo roteamento).
- `/painel/conhecimento`: listar, criar e editar documentos da base e regras; reindexar embeddings.

## Requisitos não funcionais
- Todas as rotas do painel exigem sessão.
- Métricas calculadas a partir da tabela `messages`.

## Você deve
- Exibir as métricas em cards e gráficos simples (barras CSS).

## Você não deve
- Permitir edição da base por usuários não autenticados.

## Tecnologias (Stack)
Flask, Jinja2, HTMX, TailwindCSS, Supabase.

## Criterios de aceitação
- Métricas refletem as mensagens processadas.
- Novo documento na base passa a ser usado pela Camada 3.
- Nova regra passa a ser usada pela Camada 1.

## Resultado
Operação observável e governável, evidenciando o valor do sistema híbrido.
