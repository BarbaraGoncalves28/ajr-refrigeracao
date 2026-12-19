
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.modules.quotes.models import Quote, QuoteItem


def get_quote_by_id(
    db: Session,
    quote_id: UUID,
):
    statement = (
        select(Quote)
        .options(
            selectinload(Quote.items),
            selectinload(Quote.customer),
            selectinload(Quote.service_request),
        )
        .where(Quote.id == quote_id)
    )

    return db.scalar(statement)


def get_quote_by_number(
    db: Session,
    quote_number: str,
):
    statement = select(Quote).where(
        Quote.quote_number == quote_number
    )

    return db.scalar(statement)


def create_quote(
    db: Session,
    quote: Quote,
):
    db.add(quote)
    db.flush()

    return quote


def create_quote_item(
    db: Session,
    item: QuoteItem,
):
    db.add(item)
    db.flush()

    return item


def list_quotes(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: str | None = None,
    quote_status: str | None = None,
    customer_id: UUID | None = None,
):
    statement = select(Quote)

    if search:
        term = f"%{search.strip()}%"
        statement = statement.where(
            Quote.quote_number.ilike(term)
        )

    if quote_status:
        statement = statement.where(
            Quote.status == quote_status
        )

    if customer_id:
        statement = statement.where(
            Quote.customer_id == customer_id
        )

    count_statement = select(func.count()).select_from(
        statement.order_by(None).subquery()
    )

    total = db.scalar(count_statement) or 0

    statement = (
        statement
        .options(
            selectinload(Quote.items),
            selectinload(Quote.customer),
            selectinload(Quote.service_request),
        )
        .order_by(Quote.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    items = list(db.scalars(statement).all())

    return items, total


def update_quote(
    db: Session,
    quote: Quote,
    values: dict,
):
    for field, value in values.items():
        setattr(quote, field, value)

    db.flush()

    return quote


def replace_quote_items(
    db: Session,
    quote: Quote,
    items: list[QuoteItem],
):
    quote.items.clear()

    for item in items:
        quote.items.append(item)

    db.flush()

    return quote
