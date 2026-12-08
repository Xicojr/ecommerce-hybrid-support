"""Dados iniciais da Loja Aurora (fictícia).

Fonte única para o store em memória e para o bootstrap do Supabase.
O arquivo `supabase/migrations/900_seed.sql` espelha `RULES` e `ORDERS`.
"""

from __future__ import annotations

import re
from pathlib import Path

KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "data" / "knowledge"

DEFAULT_AGENT = {
    "name": "Atendente Aurora",
    "email": "atendente@loja-aurora.com",
}

# Padrões aplicados ao texto normalizado (minúsculo, sem acentos e sem pontuação).
RULES: list[dict] = [
    {
        "name": "falar_com_humano",
        "patterns": [
            r"\bfalar com (um |uma |o |a )?(atendente|humano|pessoa|alguem)\b",
            r"\b(quero|preciso de|chama) (um |uma |o )?atendente\b",
            r"\batendimento humano\b",
        ],
        "response": (
            "Claro! Vou transferir você para um de nossos atendentes. "
            "Ele dará continuidade por aqui mesmo, neste chat."
        ),
        "action": "escalate",
        "priority": 5,
    },
    {
        "name": "saudacao",
        "patterns": [r"^(oi|ola|bom dia|boa tarde|boa noite|e ai|opa)( tudo bem)?$"],
        "response": (
            "Olá! Sou o assistente virtual da Loja Aurora. Posso ajudar com pedidos, "
            "entregas, trocas, reembolsos, pagamentos e cancelamentos. Como posso ajudar?"
        ),
        "action": "reply",
        "priority": 10,
    },
    {
        "name": "agradecimento",
        "patterns": [r"^(muito )?(obrigad[oa]|valeu|agradeco)( pela ajuda)?$"],
        "response": "Por nada! Se precisar de mais alguma coisa, é só chamar. 😊",
        "action": "reply",
        "priority": 10,
    },
    {
        "name": "horario_atendimento",
        "patterns": [
            r"\bhorario (de )?(atendimento|funcionamento)\b",
            r"\bque horas (voces )?(abrem|atendem|funcionam|fecham)\b",
        ],
        "response": (
            "Nosso atendimento humano funciona de segunda a sexta, das 8h às 20h, e aos "
            "sábados, das 9h às 14h (horário de Brasília). Este assistente virtual responde "
            "24 horas por dia."
        ),
        "action": "reply",
        "priority": 20,
    },
    {
        "name": "politica_devolucao",
        "patterns": [
            r"\b(politica|regras?) de (trocas?|devolucao|devolucoes)\b",
            r"\bqual (e )?o prazo (para|de) (troca|trocar|devolucao|devolver)\b",
        ],
        "response": (
            "Você pode trocar qualquer produto em até 30 dias após o recebimento (sem uso, com "
            "etiqueta e embalagem original), e a primeira troca tem frete grátis. Para desistir "
            "da compra, o prazo é de 7 dias, com reembolso integral. Solicite em Minha Conta > "
            "Pedidos > Solicitar troca."
        ),
        "action": "reply",
        "priority": 30,
    },
    {
        "name": "prazo_entrega_padrao",
        "patterns": [r"^qual (e )?o prazo de entrega$", r"^qual (e )?o prazo de entrega de voces$"],
        "response": (
            "O prazo conta a partir da confirmação do pagamento: capitais e regiões "
            "metropolitanas de 3 a 5 dias úteis, demais localidades de 5 a 10 dias úteis e "
            "região Norte/áreas rurais até 15 dias úteis. O prazo exato para o seu CEP aparece "
            "no carrinho."
        ),
        "action": "reply",
        "priority": 30,
    },
    {
        "name": "frete_gratis",
        "patterns": [r"\bfrete gratis\b"],
        "response": (
            "O frete é grátis em compras acima de R$ 299,00 para Sul e Sudeste e acima de "
            "R$ 399,00 para as demais regiões. O desconto é aplicado automaticamente no carrinho."
        ),
        "action": "reply",
        "priority": 40,
    },
    {
        "name": "formas_pagamento",
        "patterns": [
            r"\bformas? de pagamento\b",
            r"\bem quantas vezes (posso |da para )?parcelar\b",
        ],
        "response": (
            "Aceitamos cartão de crédito (em até 10x sem juros, parcela mínima de R$ 30,00), "
            "Pix (com 5% de desconto) e boleto bancário (vencimento em 3 dias úteis)."
        ),
        "action": "reply",
        "priority": 40,
    },
]

ORDERS: list[dict] = [
    {
        "order_number": "10231",
        "customer_name": "Ana Souza",
        "status": "em_transito",
        "carrier": "Correios",
        "tracking_code": "BR123456789BR",
        "estimated_delivery": "2026-12-10",
    },
    {
        "order_number": "10232",
        "customer_name": "Bruno Lima",
        "status": "em_separacao",
        "carrier": None,
        "tracking_code": None,
        "estimated_delivery": "2026-12-14",
    },
    {
        "order_number": "10233",
        "customer_name": "Carla Mendes",
        "status": "entregue",
        "carrier": "Loggi",
        "tracking_code": "LGI000123",
        "estimated_delivery": "2026-12-04",
    },
    {
        "order_number": "10234",
        "customer_name": "Diego Alves",
        "status": "saiu_para_entrega",
        "carrier": "Jadlog",
        "tracking_code": "JD998877",
        "estimated_delivery": "2026-12-08",
    },
    {
        "order_number": "10235",
        "customer_name": "Elisa Rocha",
        "status": "aguardando_pagamento",
        "carrier": None,
        "tracking_code": None,
        "estimated_delivery": None,
    },
    {
        "order_number": "10236",
        "customer_name": "Felipe Costa",
        "status": "cancelado",
        "carrier": None,
        "tracking_code": None,
        "estimated_delivery": None,
    },
]

_SOURCE_TYPE_RE = re.compile(r"<!--\s*source_type:\s*(\w+)\s*-->")


def load_knowledge_chunks(directory: Path = KNOWLEDGE_DIR) -> list[dict]:
    """Lê os markdowns da base de conhecimento e divide em chunks por seção (`## `)."""
    chunks: list[dict] = []
    for path in sorted(directory.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title_match = re.search(r"^# (.+)$", text, re.MULTILINE)
        doc_title = title_match.group(1).strip() if title_match else path.stem
        type_match = _SOURCE_TYPE_RE.search(text)
        source_type = type_match.group(1) if type_match else "faq"

        for section in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
            heading, _, body = section.partition("\n")
            body = body.strip()
            if not body:
                continue
            chunks.append(
                {
                    "source_type": source_type,
                    "title": f"{doc_title} — {heading.strip()}",
                    "content": body,
                }
            )
    return chunks
