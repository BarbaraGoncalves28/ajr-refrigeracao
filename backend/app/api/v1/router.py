
from fastapi import APIRouter

from app.modules.appointments.routes import router as appointments_router
from app.modules.auth.routes import router as auth_router
from app.modules.customer_auth.routes import router as customer_auth_router
from app.modules.customers.routes import router as customers_router
from app.modules.equipment.routes import router as equipment_router
from app.modules.maintenance.routes import router as maintenance_router
from app.modules.quotes.routes import router as quotes_router
from app.modules.reports.routes import router as reports_router
from app.modules.service_requests.routes import (
    admin_router as service_requests_admin_router,
    public_router as service_requests_public_router,
)
from app.modules.work_orders.routes import router as work_orders_router


api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(customer_auth_router)
api_router.include_router(customers_router)
api_router.include_router(equipment_router)
api_router.include_router(service_requests_public_router)
api_router.include_router(service_requests_admin_router)
api_router.include_router(quotes_router)
api_router.include_router(work_orders_router)
api_router.include_router(appointments_router)
api_router.include_router(maintenance_router)
api_router.include_router(reports_router)


@api_router.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "application": "AJR Refrigeracao API",
    }
