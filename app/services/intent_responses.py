"""Respostas pré-definidas por intenção (usadas pela Camada 2).

Textos alinhados à base de conhecimento oficial (`data/knowledge`).
"""

from __future__ import annotations

import re
from datetime import date

from app.repositories.base import Store

ORDER_NUMBER_RE = re.compile(r"(?<!\d)#?(\d{5})(?!\d)")

STATUS_LABELS = {
    "aguardando_pagamento": "aguardando a confirmação do pagamento",
    "em_separacao": "em separação no nosso centro de distribuição",
    "enviado": "enviado",
    "em_transito": "em trânsito com a transportadora",
    "saiu_para_entrega": "saiu para entrega e deve chegar hoje",
    "entregue": "entregue",
    "cancelado": "cancelado",
}

CANNED_RESPONSES = {
    "entrega": (
        "O prazo de entrega começa a contar após a confirmação do pagamento: capitais e regiões "
        "metropolitanas de 3 a 5 dias úteis, demais localidades de 5 a 10 dias úteis e região "
        "Norte/áreas rurais até 15 dias úteis. O frete é grátis acima de R$ 299,00 (Sul e "
        "Sudeste) ou R$ 399,00 (demais regiões). O prazo exato para o seu CEP aparece no carrinho."
    ),
    "troca": (
        "Você pode solicitar a troca em até 30 dias após o recebimento (produto sem uso, com "
        "etiqueta e embalagem original), e a primeira troca é gratuita. Se quiser desistir da "
        "compra, o prazo é de 7 dias com reembolso integral. Produtos com defeito seguem a "
        "garantia legal (90 dias para duráveis). Basta acessar Minha Conta > Pedidos > Solicitar "
        "troca: você receberá um código de postagem dos Correios, sem custo."
    ),
    "reembolso": (
        "O reembolso é liberado após a conferência do produto devolvido (até 5 dias úteis). "
        "Depois disso: cartão de crédito — estorno em até 2 faturas; Pix — até 2 dias úteis na "
        "conta de origem; boleto — até 5 dias úteis na conta bancária informada. Você também "
        "pode optar por um vale-compras com 10% de bônus, liberado na hora."
    ),
    "pagamento": (
        "Aceitamos cartão de crédito (até 10x sem juros, parcela mínima de R$ 30,00), Pix (5% "
        "de desconto, QR Code válido por 30 minutos) e boleto (vencimento em 3 dias úteis, "
        "compensação em até 2 dias úteis). Pagamentos no cartão podem passar por análise de "
        "segurança de até 48 horas."
    ),
    "cancelamento": (
        'Pedidos ainda não enviados (status "Aguardando pagamento" ou "Em separação") podem '
        "ser cancelados na hora em Minha Conta > Pedidos > Cancelar pedido. Se o pedido já foi "
        "enviado, você pode recusar a entrega ou solicitar a devolução em até 7 dias após o "
        "recebimento, com reembolso integral."
    ),
}

ASK_ORDER_NUMBER = (
    "Posso consultar isso para você agora! Me informe o número do pedido (5 dígitos, por exemplo "
    "10231). Ele está no e-mail de confirmação e em Minha Conta > Pedidos."
)


def extract_order_number(message: str) -> str | None:
    match = ORDER_NUMBER_RE.search(message)
    return match.group(1) if match else None


def _format_date(value) -> str | None:
    if not value:
        return None
    try:
        return date.fromisoformat(str(value)[:10]).strftime("%d/%m/%Y")
    except ValueError:
        return str(value)


def describe_order(order: dict) -> str:
    status = STATUS_LABELS.get(order["status"], order["status"])
    parts = [f"O pedido {order['order_number']} está {status}."]
    if order.get("carrier") and order.get("tracking_code"):
        parts.append(
            f"Transportadora: {order['carrier']} — código de rastreio {order['tracking_code']}."
        )
    eta = _format_date(order.get("estimated_delivery"))
    if eta and order["status"] not in ("entregue", "cancelado"):
        parts.append(f"Previsão de entrega: {eta}.")
    if order["status"] == "entregue":
        parts.append(
            "Se você não recebeu, verifique com a portaria ou vizinhos e me avise que eu "
            "oriento a abertura de uma contestação."
        )
    if order["status"] == "aguardando_pagamento":
        parts.append("Assim que o pagamento for confirmado, o prazo de entrega começa a contar.")
    return " ".join(parts)


def respond(intent: str, message: str, store: Store) -> tuple[str, dict]:
    """Retorna (resposta, metadados) para a intenção detectada."""
    if intent == "rastreio":
        order_number = extract_order_number(message)
        if not order_number:
            return ASK_ORDER_NUMBER, {"action": "ask_order_number"}
        order = store.get_order(order_number)
        if not order:
            return (
                f"Não encontrei o pedido {order_number}. Confira o número no e-mail de "
                "confirmação ou em Minha Conta > Pedidos e me envie novamente.",
                {"action": "order_not_found", "order_number": order_number},
            )
        return describe_order(order), {"action": "order_lookup", "order_number": order_number}

    return CANNED_RESPONSES[intent], {"action": "canned_response"}


def has_response(intent: str) -> bool:
    return intent == "rastreio" or intent in CANNED_RESPONSES
