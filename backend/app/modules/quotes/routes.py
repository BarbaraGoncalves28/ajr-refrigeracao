
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.modules.quotes.schemas import (
    QuoteCreate,
    QuoteListResponse,
    QuoteResponse,
    QuoteStatusUpdate,
    QuoteUpdate,
)
from app.modules.quotes.services import (
    create_quote_service,
    get_quote_service,
    list_quote_service,
    update_quote_service,
    update_quote_status_service,
)

router = APIRouter(
    prefix="/quotes",
    tags=["Quotes"],
    dependencies=[Depends(get_current_user)],
)

@router.post(
    "",
    response_model=QuoteResponse,
    status_code=201,
)
def create_quote_route(
    data: QuoteCreate,
    db: Session = Depends(get_db),
):
    return create_quote_service(db, data)

@router.get(
    "",
    response_model=QuoteListResponse,
)
def list_quotes_route(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None, min_length=1),
    quote_status: str | None = Query(default=None, alias="status"),
    customer_id: UUID | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return list_quote_service(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        quote_status=quote_status,
        customer_id=customer_id,
    )

@router.get(
    "/{quote_id}",
    response_model=QuoteResponse,
)
def get_quote_route(
    quote_id: UUID,
    db: Session = Depends(get_db),
):
    return get_quote_service(db, quote_id)

@router.patch(
    "/{quote_id}",
    response_model=QuoteResponse,
)
def update_quote_route(
    quote_id: UUID,
    data: QuoteUpdate,
    db: Session = Depends(get_db),
):
    return update_quote_service(db, quote_id, data)

@router.patch(
    "/{quote_id}/status",
    response_model=QuoteResponse,
)
def update_quote_status_route(
    quote_id: UUID,
    data: QuoteStatusUpdate,
    db: Session = Depends(get_db),
):
    return update_quote_status_service(
        db,
        quote_id,
        data.status,
    )