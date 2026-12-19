from app.modules.customers.services.address_service import (
    create_address,
    list_customer_addresses,
    remove_address,
    update_address,
)
from app.modules.customers.services.customer_service import (
    activate_customer,
    create_customer,
    deactivate_customer,
    get_customer,
    list_customers,
    update_customer,
)

__all__ = [
    "activate_customer",
    "create_address",
    "create_customer",
    "deactivate_customer",
    "get_customer",
    "list_customer_addresses",
    "list_customers",
    "remove_address",
    "update_address",
    "update_customer",
]
