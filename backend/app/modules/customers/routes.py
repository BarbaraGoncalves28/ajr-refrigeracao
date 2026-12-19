from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.modules.users.models.user import User
from app.modules.customers.schemas import (
    CustomerAddressCreate,
    CustomerAddressResponse,
    CustomerAddressUpdate,
    CustomerCreate,
    CustomerListResponse,
    CustomerResponse,
    CustomerUpdate,
)
from app.modules.customers.services import (
    activate_customer,
    create_address,
    create_customer,
    deactivate_customer,
    get_customer,
    list_customer_addresses,
    list_customers,
    remove_address,
    update_address,
    update_customer,
)

router = APIRouter(
    prefix="/customers",
    tags=["Customers"],
    dependencies=[Depends(get_current_user)],
)


@router.post(
    "",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_customer_route(
    data: CustomerCreate,
    db: Session = Depends(get_db),
):
    return create_customer(db, data)


@router.get(
    "",
    response_model=CustomerListResponse,
)
def list_customers_route(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None, min_length=1),
    is_active: bool | None = Query(default=True),
    db: Session = Depends(get_db),
):
    return list_customers(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        is_active=is_active,
    )


@router.get(
    "/{customer_id}",
    response_model=CustomerResponse,
)
def get_customer_route(
    customer_id: UUID,
    db: Session = Depends(get_db),
):
    return get_customer(db, customer_id)


@router.patch(
    "/{customer_id}",
    response_model=CustomerResponse,
)
def update_customer_route(
    customer_id: UUID,
    data: CustomerUpdate,
    db: Session = Depends(get_db),
):
    return update_customer(db, customer_id, data)


@router.patch(
    "/{customer_id}/activate",
    response_model=CustomerResponse,
)
def activate_customer_route(
    customer_id: UUID,
    db: Session = Depends(get_db),
):
    return activate_customer(db, customer_id)


@router.patch(
    "/{customer_id}/deactivate",
    response_model=CustomerResponse,
)
def deactivate_customer_route(
    customer_id: UUID,
    db: Session = Depends(get_db),
):
    return deactivate_customer(db, customer_id)


@router.get(
    "/{customer_id}/addresses",
    response_model=list[CustomerAddressResponse],
)
def list_customer_addresses_route(
    customer_id: UUID,
    db: Session = Depends(get_db),
):
    return list_customer_addresses(db, customer_id)


@router.post(
    "/{customer_id}/addresses",
    response_model=CustomerAddressResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_customer_address_route(
    customer_id: UUID,
    data: CustomerAddressCreate,
    db: Session = Depends(get_db),
):
    return create_address(db, customer_id, data)


@router.patch(
    "/{customer_id}/addresses/{address_id}",
    response_model=CustomerAddressResponse,
)
def update_customer_address_route(
    customer_id: UUID,
    address_id: UUID,
    data: CustomerAddressUpdate,
    db: Session = Depends(get_db),
):
    return update_address(db, customer_id, address_id, data)


@router.delete(
    "/{customer_id}/addresses/{address_id}",
    status_code=status.HTTP_200_OK,
)
def delete_customer_address_route(
    customer_id: UUID,
    address_id: UUID,
    db: Session = Depends(get_db),
):
    return remove_address(db, customer_id, address_id)
