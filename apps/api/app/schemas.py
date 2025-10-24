"""
Schemas Pydantic para validação e serialização de dados
"""
from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, Field


# Schemas base
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True


# Schemas de autenticação
class UserCreate(BaseSchema):
    email: str = Field(..., description="Email do usuário")
    password: str = Field(..., min_length=6, description="Senha do usuário")
    role: str = Field(default="viewer", description="Papel do usuário")


class UserResponse(BaseSchema):
    id: int
    email: str
    role: str
    tenant_id: int
    is_active: bool
    created_at: datetime


# Schemas de contas e campanhas
class AdAccountResponse(BaseSchema):
    id: str
    name: str
    business_id: Optional[str]
    currency: str
    timezone: str
    is_active: bool
    created_at: datetime


class CampaignResponse(BaseSchema):
    id: str
    account_id: str
    name: str
    objective: str
    status: str
    created_time: datetime
    updated_time: datetime


class AdSetResponse(BaseSchema):
    id: str
    campaign_id: str
    name: str
    optimization_goal: Optional[str]
    billing_event: Optional[str]
    daily_budget: Optional[Decimal]
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    status: str


class AdResponse(BaseSchema):
    id: str
    ad_set_id: str
    name: str
    creative_id: Optional[str]
    status: str


class CreativeResponse(BaseSchema):
    id: str
    account_id: str
    name: str
    thumbnail_url: Optional[str]
    primary_text: Optional[str]
    headline: Optional[str]
    call_to_action: Optional[str]


# Schemas de métricas
class MetricsBase(BaseSchema):
    impressions: int = 0
    clicks: int = 0
    spend: Decimal = Decimal("0.00")
    cpm: Decimal = Decimal("0.0000")
    cpc: Decimal = Decimal("0.0000")
    ctr: Decimal = Decimal("0.0000")
    conversions: int = 0
    revenue: Decimal = Decimal("0.00")
    roas: Decimal = Decimal("0.0000")
    frequency: Decimal = Decimal("0.00")
    reach: int = 0


class MetricsDailyResponse(MetricsBase):
    date: datetime
    account_id: str
    campaign_id: Optional[str]
    ad_set_id: Optional[str]
    ad_id: Optional[str]
    creative_id: Optional[str]
    breakdown_age: Optional[str]
    breakdown_gender: Optional[str]
    breakdown_region: Optional[str]
    breakdown_placement: Optional[str]
    breakdown_device_platform: Optional[str]


class MetricsHourlyResponse(MetricsBase):
    timestamp_hour: datetime
    account_id: str
    campaign_id: Optional[str]
    ad_set_id: Optional[str]
    ad_id: Optional[str]
    creative_id: Optional[str]
    breakdown_age: Optional[str]
    breakdown_gender: Optional[str]
    breakdown_region: Optional[str]
    breakdown_placement: Optional[str]
    breakdown_device_platform: Optional[str]


# Schemas de filtros e consultas
class DateRange(BaseSchema):
    from_date: datetime = Field(..., alias="from")
    to_date: datetime = Field(..., alias="to")


class MetricsFilters(BaseSchema):
    account_id: str
    from_date: datetime = Field(..., alias="from")
    to_date: datetime = Field(..., alias="to")
    granularity: str = Field(default="daily", description="daily ou hourly")
    compare_from: Optional[datetime] = None
    compare_to: Optional[datetime] = None
    breakdowns: List[str] = Field(default_factory=list)
    campaign_id: Optional[str] = None
    ad_set_id: Optional[str] = None
    ad_id: Optional[str] = None
    creative_id: Optional[str] = None
    attribution_window: Optional[int] = None


class TableFilters(BaseSchema):
    account_id: str
    from_date: datetime = Field(..., alias="from")
    to_date: datetime = Field(..., alias="to")
    granularity: str = Field(default="daily")
    breakdowns: List[str] = Field(default_factory=list)
    campaign_id: Optional[str] = None
    ad_set_id: Optional[str] = None
    ad_id: Optional[str] = None
    creative_id: Optional[str] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=1000)
    sort_by: Optional[str] = None
    sort_order: str = Field(default="desc", description="asc ou desc")


class TimeSeriesRequest(BaseSchema):
    account_id: str
    from_date: datetime = Field(..., alias="from")
    to_date: datetime = Field(..., alias="to")
    granularity: str = Field(default="daily")
    metrics: List[str] = Field(default_factory=list)
    breakdowns: List[str] = Field(default_factory=list)
    campaign_id: Optional[str] = None
    ad_set_id: Optional[str] = None
    ad_id: Optional[str] = None
    creative_id: Optional[str] = None


class TimeSeriesResponse(BaseSchema):
    metric: str
    data: List[dict]  # [{timestamp: datetime, value: number, breakdowns: {...}}]


# Schemas de overview/KPIs
class KPICard(BaseSchema):
    metric: str
    value: Decimal
    previous_value: Optional[Decimal] = None
    change_percent: Optional[Decimal] = None
    change_absolute: Optional[Decimal] = None


class OverviewResponse(BaseSchema):
    kpis: List[KPICard]
    period: DateRange
    comparison_period: Optional[DateRange] = None


# Schemas de ingestão
class BackfillRequest(BaseSchema):
    account_id: str
    from_date: datetime = Field(..., alias="from")
    to_date: datetime = Field(..., alias="to")
    levels: List[str] = Field(default=["campaign", "adset", "ad", "creative"])
    breakdowns: List[str] = Field(default_factory=list)
    granularity: str = Field(default="daily", description="daily ou hourly")


class SyncLatestRequest(BaseSchema):
    account_id: str
    levels: List[str] = Field(default=["campaign", "adset", "ad", "creative"])
    breakdowns: List[str] = Field(default_factory=list)


# Schemas de targets/alertas
class TargetCreate(BaseSchema):
    account_id: Optional[str] = None
    campaign_id: Optional[str] = None
    ad_set_id: Optional[str] = None
    target_type: str
    target_value: Decimal
    effective_from: datetime
    effective_to: Optional[datetime] = None


class TargetResponse(BaseSchema):
    id: int
    account_id: Optional[str]
    campaign_id: Optional[str]
    ad_set_id: Optional[str]
    target_type: str
    target_value: Decimal
    effective_from: datetime
    effective_to: Optional[datetime]
    is_active: bool
    created_at: datetime


# Schemas de resposta de API
class HealthResponse(BaseSchema):
    status: str
    timestamp: datetime
    version: str
    dependencies: dict


class PaginatedResponse(BaseSchema):
    data: List[dict]
    total: int
    page: int
    page_size: int
    total_pages: int


# Schemas de OAuth Meta
class MetaOAuthStartRequest(BaseSchema):
    tenant_id: int


class MetaOAuthCallbackRequest(BaseSchema):
    code: str
    state: str
    tenant_id: int


class MetaOAuthResponse(BaseSchema):
    success: bool
    message: str
    account_id: Optional[str] = None
