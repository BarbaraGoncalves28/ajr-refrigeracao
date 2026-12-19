from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.modules.service_requests.models.service_request import ServiceRequest


def get_service_request_by_id(
    db: Session,
    request_id: UUID,
):
    statement = (
        select(ServiceRequest)
        .options(
            selectinload(ServiceRequest.service),
            selectinload(ServiceRequest.attachments),
        )
        .where(ServiceRequest.id == request_id)
    )

    return db.scalar(statement)


def create_service_request(
    db: Session,
    values: dict,
):
    service_request = ServiceRequest(**values)
    db.add(service_request)
    db.flush()

    return service_request


def list_service_requests(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: str | None = None,
    request_status: str | None = None,
    customer_id: UUID | None = None,
):
    statement = select(ServiceRequest)

    if search:
        term = f"%{search.strip()}%"
        statement = statement.where(
            or_(
                ServiceRequest.contact_name.ilike(term),
                ServiceRequest.contact_phone.ilike(term),
                ServiceRequest.contact_email.ilike(term),
                ServiceRequest.problem_description.ilike(term),
            )
        )

    if request_status:
        statement = statement.where(
            ServiceRequest.status == request_status
        )

    if customer_id:
        statement = statement.where(
            ServiceRequest.customer_id == customer_id
        )

    count_statement = select(func.count()).select_from(
        statement.order_by(None).subquery()
    )

    total = db.scalar(count_statement) or 0

    statement = (
        statement
        .options(
            selectinload(ServiceRequest.service),
            selectinload(ServiceRequest.attachments),
        )
        .order_by(ServiceRequest.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    items = list(db.scalars(statement).all())

    return items, total


def update_service_request(
    db: Session,
    service_request: ServiceRequest,
    values: dict,
):
    for field, value in values.items():
        setattr(service_request, field, value)

    db.flush()
    return service_request
