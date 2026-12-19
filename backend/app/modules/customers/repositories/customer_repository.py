from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.modules.customers.models.address import CustomerAddress
from app.modules.customers.models.customer import Customer


def get_customer_by_id(
    db: Session,
    customer_id: UUID,
) -> Customer | None:
    statement = (
        select(Customer)
        .options(selectinload(Customer.addresses))
        .where(Customer.id == customer_id)
    )

    return db.scalar(statement)


def get_customer_by_document(
    db: Session,
    document: str,
    exclude_id: UUID | None = None,
) -> Customer | None:
    statement = select(Customer).where(Customer.document == document)

    if exclude_id is not None:
        statement = statement.where(Customer.id != exclude_id)

    return db.scalar(statement)


def list_customers(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: str | None = None,
    is_active: bool | None = None,
) -> tuple[list[Customer], int]:
    statement = select(Customer).options(selectinload(Customer.addresses))
    count_statement = select(func.count(Customer.id))

    if search:
        search_term = f"%{search.strip()}%"
        search_filter = or_(
            Customer.name.ilike(search_term),
            Customer.phone.ilike(search_term),
            Customer.whatsapp.ilike(search_term),
            Customer.email.ilike(search_term),
            Customer.document.ilike(search_term),
        )
        statement = statement.where(search_filter)
        count_statement = count_statement.where(search_filter)

    if is_active is not None:
        statement = statement.where(Customer.is_active == is_active)
        count_statement = count_statement.where(Customer.is_active == is_active)

    total = db.scalar(count_statement) or 0

    statement = (
        statement
        .order_by(Customer.name.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    customers = list(db.scalars(statement).all())

    return customers, total


def create_customer(
    db: Session,
    customer_data: dict,
) -> Customer:
    customer = Customer(**customer_data)

    db.add(customer)
    db.flush()

    return customer


def update_customer(
    db: Session,
    customer: Customer,
    customer_data: dict,
) -> Customer:
    for field, value in customer_data.items():
        setattr(customer, field, value)

    db.flush()

    return customer


def deactivate_customer(
    db: Session,
    customer: Customer,
) -> Customer:
    customer.is_active = False
    db.flush()

    return customer


def activate_customer(
    db: Session,
    customer: Customer,
) -> Customer:
    customer.is_active = True
    db.flush()

    return customer


def get_address_by_id(
    db: Session,
    address_id: UUID,
    customer_id: UUID,
) -> CustomerAddress | None:
    statement = select(CustomerAddress).where(
        CustomerAddress.id == address_id,
        CustomerAddress.customer_id == customer_id,
    )

    return db.scalar(statement)


def create_customer_address(
    db: Session,
    customer_id: UUID,
    address_data: dict,
) -> CustomerAddress:
    address = CustomerAddress(
        customer_id=customer_id,
        **address_data,
    )

    db.add(address)
    db.flush()

    return address


def update_customer_address(
    db: Session,
    address: CustomerAddress,
    address_data: dict,
) -> CustomerAddress:
    for field, value in address_data.items():
        setattr(address, field, value)

    db.flush()

    return address


def delete_customer_address(
    db: Session,
    address: CustomerAddress,
) -> None:
    db.delete(address)
    db.flush()


def clear_primary_addresses(
    db: Session,
    customer_id: UUID,
    exclude_address_id: UUID | None = None,
) -> None:
    statement = select(CustomerAddress).where(
        CustomerAddress.customer_id == customer_id,
        CustomerAddress.is_primary.is_(True),
    )

    if exclude_address_id is not None:
        statement = statement.where(
            CustomerAddress.id != exclude_address_id
        )

    addresses = db.scalars(statement).all()

    for address in addresses:
        address.is_primary = False

    db.flush()
