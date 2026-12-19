from app.modules.customers.repositories.customer_repository import (
    activate_customer,
    clear_primary_addresses,
    create_customer,
    create_customer_address,
    deactivate_customer,
    delete_customer_address,
    get_address_by_id,
    get_customer_by_document,
    get_customer_by_id,
    list_customers,
    update_customer,
    update_customer_address,
)

__all__ = [
    "activate_customer",
    "clear_primary_addresses",
    "create_customer",
    "create_customer_address",
    "deactivate_customer",
    "delete_customer_address",
    "get_address_by_id",
    "get_customer_by_document",
    "get_customer_by_id",
    "list_customers",
    "update_customer",
    "update_customer_address",
]
