from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.modules.customers.services.customer_service import (
    get_customer_or_404,
)
from app.modules.services.models.service_catalog import ServiceCatalog
from app.modules.service_requests.models.service_request import ServiceRequest
from app.modules.service_requests.repositories.service_request_repository import (
    create_service_request as repository_create_service_request,
    get_service_request_by_id,
    list_service_requests as repository_list_service_requests,
    update_service_request as repository_update_service_request,
)
from app.modules.service_requests.schemas.service_request import (
    ServiceRequestPublicCreate,
)

ALLOWED_TRANSITIONS = {
    "pending": {"in_review", "rejected"},
    "in_review": {"rejected"},
    "rejected": {"pending"},
    "converted": set(),
}

def get_request_or_404(
    db: Session,
    request_id: UUID,
) -> ServiceRequest:
    service_request = get_service_request_by_id(db, request_id)

    if service_request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Solicitação não encontrada.",
        )

    return service_request

def validate_service_catalog(
    db: Session,
    service_catalog_id: UUID | None,
):
    if service_catalog_id is None:
        return

    service = db.get(ServiceCatalog, service_catalog_id)

    if service is None or not service.is_active:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O serviço selecionado não está disponível.",
        )

def create_public_service_request(
    db: Session,
    data: ServiceRequestPublicCreate,
):
    values = data.model_dump()

    if values.get("contact_email"):
        values["contact_email"] = str(values["contact_email"]).lower()

    validate_service_catalog(
        db,
        values.get("service_catalog_id"),
    )

    values["contact_name"] = values["contact_name"].strip()
    values["contact_phone"] = values["contact_phone"]
    values["service_address"] = values["service_address"].strip()
    values["problem_description"] = values["problem_description"].strip()

    if values.get("equipment_description"):
        values["equipment_description"] = (
            values["equipment_description"].strip() or None
        )

    # Dados administrativos nunca são recebidos do formulário público.
    values["customer_id"] = None
    values["status"] = "pending"
    values["internal_notes"] = None

    try:
        service_request = repository_create_service_request(db, values)
        request_id = service_request.id
        db.commit()

        return get_request_or_404(db, request_id)

    except Exception:
        db.rollback()
        raise

def list_requests(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: str | None = None,
    request_status: str | None = None,
    customer_id: UUID | None = None,
):
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Parâmetros de paginação inválidos.",
        )

    valid_statuses = {
        "pending",
        "in_review",
        "converted",
        "rejected",
    }

    if request_status and request_status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Status de solicitação inválido.",
        )

    items, total = repository_list_service_requests(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        request_status=request_status,
        customer_id=customer_id,
    )

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size,
    }

def get_service_request(
    db: Session,
    request_id: UUID,
):
    return get_request_or_404(db, request_id)

def update_request_status(
    db: Session,
    request_id: UUID,
    new_status: str,
):
    service_request = get_request_or_404(db, request_id)
    current_status = service_request.status

    if new_status not in ALLOWED_TRANSITIONS.get(current_status, set()):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Não é possível alterar o status de "
                f"'{current_status}' para '{new_status}'."
            ),
        )

    try:
        repository_update_service_request(
            db,
            service_request,
            {"status": new_status},
        )
        db.commit()

        return get_request_or_404(db, request_id)

    except Exception:
        db.rollback()
        raise

def update_request_notes(
    db: Session,
    request_id: UUID,
    internal_notes: str | None,
):
    service_request = get_request_or_404(db, request_id)

    try:
        repository_update_service_request(
            db,
            service_request,
            {"internal_notes": internal_notes},
        )
        db.commit()

        return get_request_or_404(db, request_id)

    except Exception:
        db.rollback()
        raise

def associate_request_customer(
    db: Session,
    request_id: UUID,
    customer_id: UUID,
):
    service_request = get_request_or_404(db, request_id)
    customer = get_customer_or_404(db, customer_id)

    try:
        repository_update_service_request(
            db,
            service_request,
            {"customer_id": customer.id},
        )
        db.commit()

        return get_request_or_404(db, request_id)

    except Exception:
        db.rollback()
        raise
