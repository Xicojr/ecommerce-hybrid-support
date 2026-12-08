# Camada 2 — Classificador de Intenção

## Escopo
Back-End, IA (ML)

## Contexto
O classificador oferece melhor adaptação semântica que regras e é ideal para roteamento.
Ele detecta a intenção e identifica casos que precisam da Camada 3.

## Requisitos funcionais
- Intenções: `entrega`, `rastreio`, `troca`, `reembolso`, `pagamento`, `cancelamento`, `outro`.
- Dataset rotulado em `data/intents_dataset.csv` (texto, intenção) com variações linguísticas.
- Pipeline scikit-learn: `TfidfVectorizer` (n-gramas de palavra e caractere) + `LogisticRegression`.
- Retornar `intent` e `confidence` (probabilidade da classe prevista).
- Se `confidence >= CLASSIFIER_CONFIDENCE_THRESHOLD` e a intenção tiver resposta padrão → responder.
- Intenção `rastreio` com número de pedido na mensagem → consultar tabela `orders` e responder o status.
- Marcadores de complexidade (ex.: "consta entregue mas não recebi", negações, múltiplas intenções)
  forçam o encaminhamento para a Camada 3 mesmo com confiança alta.
- Script de treino com relatório de métricas (accuracy, F1 por classe).

## Requisitos não funcionais
- Modelo treinado na inicialização se não houver artefato salvo (dataset pequeno, < 1 s).
- Inferência em memória, < 20 ms.

## Você deve
- Usar validação cruzada no script de treino e documentar as métricas.

## Você não deve
- Responder com a resposta padrão quando a confiança estiver abaixo do threshold.

## Tecnologias (Stack)
scikit-learn, numpy.

## Criterios de aceitação
- "Quero devolver o tênis que comprei" → `troca` com confiança acima do threshold.
- "Meu pedido 10234 está onde?" → consulta ao pedido 10234.
- "O rastreio diz entregue mas não chegou nada" → encaminhado para a Camada 3.

## Resultado
Roteamento inteligente e barato, reduzindo chamadas ao LLM.
