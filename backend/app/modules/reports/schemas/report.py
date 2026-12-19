from decimal import Decimal

from pydantic import BaseModel, Field


class StatusCount(BaseModel):
    status: str
    count: int


class PeriodCount(BaseModel):
    period: str
    count: int


class OverviewReportResponse(BaseModel):
    total_customers: int
    active_customers: int
    total_equipment: int
    active_equipment: int
    total_service_requests: int
    total_quotes: int
    total_work_orders: int
    completed_work_orders: int
    scheduled_appointments: int


class WorkOrderReportResponse(BaseModel):
    total: int
    total_value: Decimal
    completed_value: Decimal
    by_status: list[StatusCount] = Field(default_factory=list)
    by_period: list[PeriodCount] = Field(default_factory=list)


class QuoteReportResponse(BaseModel):
    total: int
    total_quoted_amount: Decimal
    approved_quoted_amount: Decimal
    by_status: list[StatusCount] = Field(default_factory=list)
    by_period: list[PeriodCount] = Field(default_factory=list)


class ServiceRequestReportResponse(BaseModel):
    total: int
    by_status: list[StatusCount] = Field(default_factory=list)
    by_period: list[PeriodCount] = Field(default_factory=list)


class MaintenanceReportResponse(BaseModel):
    total_completed: int
    by_period: list[PeriodCount] = Field(default_factory=list)
