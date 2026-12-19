
from datetime import datetime, timezone
from decimal import Decimal
from math import ceil
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.modules.customers.models.customer import Customer
from app.modules.equipment.models.equipment import Equipment
from app.modules.quotes.models.quote import Quote
from app.modules.service_requests.models.service_request import ServiceRequest
from app.modules.services.models.service_catalog import ServiceCatalog
from app.modules.work_orders.models.work_order import WorkOrder, WorkOrderItem
from app.modules.work_orders.repositories.work_order_repository import (
    create_work_order,
    get_work_order_by_id,
    get_work_order_by_number,
    get_work_order_by_quote_id,
    list_work_orders,
    replace_work_order_items,
    update_work_order,
)
from app.modules.work_orders.schemas.work_order import (
    WorkOrderCreate,
    WorkOrderExecutionUpdate,
    WorkOrderUpdate,
)


ALLOWED_TRANSITIONS = {
    "open": {"scheduled", "in_progress", "cancelled"},
    "scheduled": {"in_progress", "cancelled"},
    "in_progress": {
        "waiting_approval",
        "waiting_parts",
        "completed",
        "cancelled",
    },
    "waiting_approval": {"in_progress", "cancelled"},
    "waiting_parts": {"in_progress", "cancelled"},
    "completed": set(),
    "cancelled": set(),
}


def get_work_order_or_404(
    db: Session,
    work_order_id: UUID,
) -> WorkOrder:
    work_order = get_work_order_by_id(db, work_order_id)

    if not work_order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ordem de serviço não encontrada.",
        )

    return work_order


def get_active_customer_or_404(
    db: Session,
    customer_id: UUID,
) -> Customer:
    customer = db.get(Customer, customer_id)

    if not customer or not customer.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente não encontrado ou inativo.",
        )

    return customer


def validate_equipment(
    db: Session,
    equipment_id: UUID | None,
    customer_id: UUID,
) -> Equipment | None:
    if equipment_id is None:
        return None

    equipment = db.get(Equipment, equipment_id)

    if not equipment or not equipment.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipamento não encontrado ou inativo.",
        )

    if equipment.customer_id != customer_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O equipamento não pertence ao cliente informado.",
        )

    return equipment


def validate_catalog_items(
    db: Session,
    items: list,
) -> None:
    for item in items:
        if item.service_catalog_id is None:
            continue

        catalog_item = db.get(
            ServiceCatalog,
            item.service_catalog_id,
        )

        if not catalog_item or not catalog_item.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Um dos serviços informados não existe ou está inativo.",
            )


def build_work_order_items(
    items: list,
) -> list[WorkOrderItem]:
    return [
        WorkOrderItem(
            service_catalog_id=item.service_catalog_id,
            description=(
                f"{item.description} — {item.details}"
                if getattr(item, "details", None)
                else item.description
            ),
            item_type=getattr(item, "item_type", "service"),
            quantity=item.quantity,
            unit_price=item.unit_price,
        )
        for item in items
    ]


def generate_order_number() -> str:
    now = datetime.now(timezone.utc)
    return f"OS-{now.strftime('%Y%m%d%H%M%S%f')}"


def calculate_work_order_total(
    work_order: WorkOrder,
) -> Decimal:
    return sum(
        (
            item.quantity * item.unit_price
            for item in work_order.items
        ),
        Decimal("0.00"),
    )


def create_work_order_service(
    db: Session,
    data: WorkOrderCreate,
) -> WorkOrder:
    customer = get_active_customer_or_404(db, data.customer_id)

    validate_equipment(
        db,
        data.equipment_id,
        customer.id,
    )

    quote = None
    items_to_create = data.items
    service_description = data.service_description

    if data.quote_id:
        quote = db.scalar(
            select(Quote)
            .options(selectinload(Quote.items))
            .where(Quote.id == data.quote_id)
        )

        if not quote:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Orçamento não encontrado.",
            )

        if quote.status != "approved":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Somente orçamentos aprovados podem gerar ordens de serviço.",
            )

        if quote.customer_id != customer.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="O orçamento não pertence ao cliente informado.",
            )

        if get_work_order_by_quote_id(db, quote.id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Este orçamento já possui uma ordem de serviço.",
            )

        if not quote.items:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="O orçamento não possui itens para conversão.",
            )

        items_to_create = quote.items

        service_description = "; ".join(
            item.description for item in quote.items
        )

    validate_catalog_items(db, items_to_create)

    work_order = WorkOrder(
        customer_id=customer.id,
        equipment_id=data.equipment_id,
        quote_id=quote.id if quote else None,
        order_number=generate_order_number(),
        status="open",
        service_description=service_description,
        technical_notes=data.technical_notes,
    )

    work_order.items = build_work_order_items(items_to_create)

    try:
        create_work_order(db, work_order)

        if quote and quote.service_request_id:
            service_request = db.get(
                ServiceRequest,
                quote.service_request_id,
            )

            if service_request:
                service_request.status = "converted"

        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível criar a ordem de serviço. Verifique se o orçamento já foi convertido.",
        )

    return get_work_order_or_404(db, work_order.id)


def list_work_order_service(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: str | None = None,
    work_order_status: str | None = None,
    customer_id: UUID | None = None,
    equipment_id: UUID | None = None,
) -> dict:
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Parâmetros de paginação inválidos.",
        )

    if work_order_status and work_order_status not in ALLOWED_TRANSITIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status de ordem de serviço inválido.",
        )

    if customer_id:
        get_active_customer_or_404(db, customer_id)

    work_orders, total = list_work_orders(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        status=work_order_status,
        customer_id=customer_id,
        equipment_id=equipment_id,
    )

    return {
        "items": work_orders,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": ceil(total / page_size) if total else 0,
    }


def get_work_order_service(
    db: Session,
    work_order_id: UUID,
) -> WorkOrder:
    return get_work_order_or_404(db, work_order_id)


def update_work_order_service(
    db: Session,
    work_order_id: UUID,
    data: WorkOrderUpdate,
) -> WorkOrder:
    work_order = get_work_order_or_404(db, work_order_id)

    if work_order.status != "open":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Somente ordens de serviço abertas podem ser editadas.",
        )

    values = data.model_dump(exclude_unset=True)
    items_data = values.pop("items", None)

    customer_id = values.get("customer_id", work_order.customer_id)
    equipment_id = values.get("equipment_id", work_order.equipment_id)

    get_active_customer_or_404(db, customer_id)
    validate_equipment(db, equipment_id, customer_id)

    if work_order.quote_id:
        if "customer_id" in values and customer_id != work_order.customer_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Não é permitido alterar o cliente de uma OS originada de orçamento.",
            )

        if items_data is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Os itens de uma OS originada de orçamento não podem ser alterados por esta operação.",
            )

    if items_data is not None:
        validate_catalog_items(db, data.items)

        new_items = build_work_order_items(data.items)

    try:
        update_work_order(db, work_order, values)

        if items_data is not None:
            replace_work_order_items(
                db,
                work_order,
                new_items,
            )

        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar a ordem de serviço.",
        )

    return get_work_order_or_404(db, work_order_id)


def update_work_order_execution_service(
    db: Session,
    work_order_id: UUID,
    data: WorkOrderExecutionUpdate,
) -> WorkOrder:
    work_order = get_work_order_or_404(db, work_order_id)

    if work_order.status not in {
        "open",
        "scheduled",
        "in_progress",
        "waiting_approval",
        "waiting_parts",
    }:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não é possível registrar execução em uma OS encerrada.",
        )

    if data.started_at.tzinfo is None or data.started_at.utcoffset() is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A data de início deve conter fuso horário.",
        )

    if data.completed_at:
        if data.completed_at.tzinfo is None or data.completed_at.utcoffset() is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A data de conclusão deve conter fuso horário.",
            )

        if data.completed_at < data.started_at:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A conclusão não pode ser anterior ao início do serviço.",
            )

    if data.next_maintenance_at:
        if (
            data.next_maintenance_at.tzinfo is None
            or data.next_maintenance_at.utcoffset() is None
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A data da próxima manutenção deve conter fuso horário.",
            )

    work_order.diagnosis = data.diagnosis
    work_order.performed_services = data.performed_services
    work_order.started_at = data.started_at
    work_order.next_maintenance_at = data.next_maintenance_at

    if data.completed_at:
        work_order.completed_at = data.completed_at
        work_order.status = "completed"
    elif work_order.status in {"open", "scheduled"}:
        work_order.status = "in_progress"

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível registrar a execução da ordem de serviço.",
        )

    return get_work_order_or_404(db, work_order_id)


def update_work_order_status_service(
    db: Session,
    work_order_id: UUID,
    new_status: str,
) -> WorkOrder:
    work_order = get_work_order_or_404(db, work_order_id)

    allowed = ALLOWED_TRANSITIONS.get(work_order.status, set())

    if new_status not in allowed:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Não é permitida a mudança de {work_order.status} para {new_status}.",
        )

    if new_status == "completed":
        if not all(
            [
                work_order.diagnosis,
                work_order.performed_services,
                work_order.started_at,
                work_order.completed_at,
            ]
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Para concluir a OS, registre diagnóstico, serviços executados e datas de início e conclusão.",
            )

        if work_order.completed_at < work_order.started_at:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A conclusão não pode ser anterior ao início do serviço.",
            )

    work_order.status = new_status

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar o status da ordem de serviço.",
        )

    return get_work_order_or_404(db, work_order_id)
