from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.modules.reports.repositories import (
    get_maintenance_report,
    get_overview_report,
    get_quote_report,
    get_service_request_report,
    get_work_order_report,
)


def validate_report_period(
    date_from: datetime | None,
    date_until: datetime | None,
) -> None:
    for value, field_name in (
        (date_from, "A data inicial"),
        (date_until, "A data final"),
    ):
        if value is not None and (
            value.tzinfo is None or value.utcoffset() is None
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{field_name} deve conter informação de fuso horário.",
            )

    if date_from and date_until and date_until < date_from:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A data final não pode ser anterior à data inicial.",
        )


def get_overview_report_service(db: Session) -> dict:
    return get_overview_report(db)


def get_work_order_report_service(
    db: Session,
    date_from: datetime | None = None,
    date_until: datetime | None = None,
) -> dict:
    validate_report_period(date_from, date_until)
    return get_work_order_report(db, date_from, date_until)


def get_quote_report_service(
    db: Session,
    date_from: datetime | None = None,
    date_until: datetime | None = None,
) -> dict:
    validate_report_period(date_from, date_until)
    return get_quote_report(db, date_from, date_until)


def get_service_request_report_service(
    db: Session,
    date_from: datetime | None = None,
    date_until: datetime | None = None,
) -> dict:
    validate_report_period(date_from, date_until)
    return get_service_request_report(db, date_from, date_until)


def get_maintenance_report_service(
    db: Session,
    date_from: datetime | None = None,
    date_until: datetime | None = None,
) -> dict:
    validate_report_period(date_from, date_until)
    return get_maintenance_report(db, date_from, date_until)
