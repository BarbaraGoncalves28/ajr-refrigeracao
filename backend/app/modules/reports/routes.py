from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.modules.reports.schemas import (
    MaintenanceReportResponse,
    OverviewReportResponse,
    QuoteReportResponse,
    ServiceRequestReportResponse,
    WorkOrderReportResponse,
)
from app.modules.reports.services import (
    get_maintenance_report_service,
    get_overview_report_service,
    get_quote_report_service,
    get_service_request_report_service,
    get_work_order_report_service,
)

router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/overview", response_model=OverviewReportResponse)
def get_overview(
    db: Session = Depends(get_db),
):
    return get_overview_report_service(db)


@router.get("/work-orders", response_model=WorkOrderReportResponse)
def get_work_order_report(
    date_from: datetime | None = Query(default=None),
    date_until: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return get_work_order_report_service(db, date_from, date_until)


@router.get("/quotes", response_model=QuoteReportResponse)
def get_quote_report(
    date_from: datetime | None = Query(default=None),
    date_until: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return get_quote_report_service(db, date_from, date_until)


@router.get("/service-requests", response_model=ServiceRequestReportResponse)
def get_service_request_report(
    date_from: datetime | None = Query(default=None),
    date_until: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return get_service_request_report_service(db, date_from, date_until)


@router.get("/maintenance", response_model=MaintenanceReportResponse)
def get_maintenance_report(
    date_from: datetime | None = Query(default=None),
    date_until: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return get_maintenance_report_service(db, date_from, date_until)
