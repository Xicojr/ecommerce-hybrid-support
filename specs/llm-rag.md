# Camada 3 — LLM Controlado com RAG

## Escopo
Back-End, Banco de Dados, IA (LLM)

## Contexto
Casos ambíguos ou com nuance semântica exigem interpretação. O LLM só é ativado quando necessário e
responde exclusivamente com base em fontes autorizadas, mitigando hallucinations.

## Requisitos funcionais
- Tabela `knowledge_base` com documentos do tipo `faq`, `policy` e `operational`, divididos em chunks
  com `embedding vector(1536)` (pgvector).
- Função SQL `match_knowledge(query_embedding, match_count)` para busca por similaridade.
- Recuperar os top-k chunks relevantes (k = 4) e montar o contexto.
- Prompt de sistema restritivo: responder apenas com base no contexto; se não houver informação,
  declarar que não sabe.
- Saída estruturada (JSON): `{ answer, confidence, sources[], needs_human }`.
- Validação pós-resposta: confiança mínima, fontes citadas existentes no contexto; caso contrário,
  escalonar.
- Registrar tokens de entrada/saída e custo estimado.
- Fallback sem OpenAI: busca lexical (TF-IDF) na base e resposta extrativa do trecho mais relevante,
  com confiança proporcional à similaridade.

## Requisitos não funcionais
- Timeout de 15 s na chamada ao LLM; em erro, escalonar.
- Temperatura baixa (0.1) para consistência.

## Você deve
- Incluir os IDs/títulos das fontes na resposta exibida ao cliente.
- Passar ao LLM a intenção detectada pela Camada 2 como dica.

## Você não deve
- Permitir que o LLM invente prazos, valores ou políticas fora do contexto.
- Usar agentes autônomos ou ferramentas (overengineering para este caso).

## Tecnologias (Stack)
OpenAI (`gpt-4o-mini`, `text-embedding-3-small`), Supabase pgvector, scikit-learn (fallback).

## Criterios de aceitação
- Pergunta coberta pela base → resposta com pelo menos uma fonte.
- Pergunta fora da base → `needs_human = true` e ticket criado.
- Sem `OPENAI_API_KEY` → fallback extrativo funciona.

## Resultado
Respostas contextualizadas, rastreáveis e alinhadas às políticas da empresa.
