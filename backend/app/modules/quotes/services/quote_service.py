
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.customers.services.customer_service import (
    get_customer_or_404,
)
from app.modules.quotes.models import Quote, QuoteItem
from app.modules.quotes.repositories import (
    create_quote,
    get_quote_by_id,
    list_quotes as repository_list_quotes,
    replace_quote_items,
    update_quote,
)
from app.modules.quotes.schemas import QuoteCreate, QuoteUpdate
from app.modules.services.models.service_catalog import ServiceCatalog
from app.modules.service_requests.models.service_request import ServiceRequest


VALID_STATUSES = {
    "draft",
    "sent",
    "approved",
    "rejected",
    "expired",
}

ALLOWED_TRANSITIONS = {
    "draft": {"sent"},
    "sent": {"approved", "rejected", "expired"},
    "approved": set(),
    "rejected": set(),
    "expired": set(),
}


def get_quote_or_404(db: Session, quote_id: UUID) -> Quote:
    quote = get_quote_by_id(db, quote_id)

    if quote is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Orçamento não encontrado.",
        )

    return quote


def validate_service_request(
    db: Session,
    service_request_id: UUID | None,
    customer_id: UUID,
):
    if service_request_id is None:
        return

    service_request = db.get(ServiceRequest, service_request_id)

    if service_request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Solicitação de serviço não encontrada.",
        )

    if service_request.status == "rejected":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não é possível criar orçamento para uma solicitação rejeitada.",
        )

    if (
        service_request.customer_id is not None
        and service_request.customer_id != customer_id
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A solicitação não pertence ao cliente informado.",
        )


def validate_quote_items(db: Session, items: list):
    for item in items:
        if item.service_catalog_id is None:
            continue

        service = db.get(
            ServiceCatalog,
            item.service_catalog_id,
        )

        if service is None or not service.is_active:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Um dos serviços selecionados não está disponível.",
            )


def calculate_quote_subtotal(quote: Quote) -> Decimal:
    return sum(
        (
            item.quantity * item.unit_price
            for item in quote.items
        ),
        start=Decimal("0.00"),
    )


def quote_response_values(quote: Quote) -> dict:
    subtotal = calculate_quote_subtotal(quote)

    return {
        "subtotal": subtotal,
        "total": subtotal,
    }


def create_quote_service(
    db: Session,
    data: QuoteCreate,
):
    customer = get_customer_or_404(db, data.customer_id)

    validate_service_request(
        db,
        data.service_request_id,
        customer.id,
    )
    validate_quote_items(db, data.items)

    now = datetime.now(timezone.utc)

    if data.valid_until and data.valid_until <= now:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A validade do orçamento deve ser uma data futura.",
        )

    quote_number = f"ORC-{now.strftime('%Y%m%d%H%M%S%f')}"

    quote = Quote(
        customer_id=customer.id,
        service_request_id=data.service_request_id,
        quote_number=quote_number,
        status="draft",
        valid_until=data.valid_until,
        notes=data.notes,
        terms=data.terms,
    )

    for item_data in data.items:
        quote.items.append(
            QuoteItem(**item_data.model_dump())
        )

    try:
        db.add(quote)
        db.commit()

        return get_quote_or_404(db, quote.id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível cadastrar o orçamento.",
        )


def list_quote_service(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: str | None = None,
    quote_status: str | None = None,
    customer_id: UUID | None = None,
):
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Parâmetros de paginação inválidos.",
        )

    if quote_status and quote_status not in VALID_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Status de orçamento inválido.",
        )

    if customer_id:
        get_customer_or_404(db, customer_id)

    items, total = repository_list_quotes(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        quote_status=quote_status,
        customer_id=customer_id,
    )

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size,
    }


def get_quote_service(db: Session, quote_id: UUID):
    return get_quote_or_404(db, quote_id)


def update_quote_service(
    db: Session,
    quote_id: UUID,
    data: QuoteUpdate,
):
    quote = get_quote_or_404(db, quote_id)

    if quote.status != "draft":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Somente orçamentos em rascunho podem ser editados.",
        )

    values = data.model_dump(exclude_unset=True)
    items_data = values.pop("items", None)

    customer_id = values.get("customer_id", quote.customer_id)
    service_request_id = values.get(
        "service_request_id",
        quote.service_request_id,
    )

    get_customer_or_404(db, customer_id)

    validate_service_request(
        db,
        service_request_id,
        customer_id,
    )

    if "valid_until" in values:
        valid_until = values["valid_until"]

        if valid_until is not None:
            now = datetime.now(timezone.utc)

            if valid_until <= now:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="A validade do orçamento deve ser uma data futura.",
                )

    try:
        update_quote(db, quote, values)

        if items_data is not None:
            validate_quote_items(db, data.items)

            new_items = [
                QuoteItem(**item.model_dump())
                for item in data.items
            ]

            replace_quote_items(
                db,
                quote,
                new_items,
            )

        db.commit()

        return get_quote_or_404(db, quote_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar o orçamento.",
        )


def update_quote_status_service(
    db: Session,
    quote_id: UUID,
    new_status: str,
):
    quote = get_quote_or_404(db, quote_id)
    current_status = quote.status

    if new_status not in ALLOWED_TRANSITIONS.get(current_status, set()):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Não é possível alterar o status de "
                f"'{current_status}' para '{new_status}'."
            ),
        )

    now = datetime.now(timezone.utc)

    if new_status == "approved":
        if quote.valid_until and quote.valid_until <= now:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Não é possível aprovar um orçamento vencido.",
            )

    values = {"status": new_status}

    if new_status == "sent":
        values["issued_at"] = now

    try:
        update_quote(db, quote, values)
        db.commit()

        return get_quote_or_404(db, quote_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar o status do orçamento.",
        )
