"""
Endpoints para métricas e analytics
"""
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from app.database import get_db
from app.models import MetricsDaily, MetricsHourly, AdAccount, Campaign, AdSet, Ad, Creative
from app.schemas import (
    MetricsFilters, TableFilters, TimeSeriesRequest, TimeSeriesResponse,
    OverviewResponse, KPICard, DateRange, PaginatedResponse
)

router = APIRouter()


@router.get("/metrics/overview", response_model=OverviewResponse)
async def get_overview(
    account_id: str = Query(..., description="ID da conta"),
    from_date: datetime = Query(..., alias="from", description="Data inicial"),
    to_date: datetime = Query(..., alias="to", description="Data final"),
    granularity: str = Query("daily", description="daily ou hourly"),
    compare_from: Optional[datetime] = Query(None, description="Data inicial do período de comparação"),
    compare_to: Optional[datetime] = Query(None, description="Data final do período de comparação"),
    breakdowns: List[str] = Query(default=[], description="Breakdowns para aplicar"),
    campaign_id: Optional[str] = Query(None, description="ID da campanha"),
    ad_set_id: Optional[str] = Query(None, description="ID do conjunto de anúncios"),
    ad_id: Optional[str] = Query(None, description="ID do anúncio"),
    creative_id: Optional[str] = Query(None, description="ID do criativo"),
    db: Session = Depends(get_db)
):
    """Obter overview com KPIs principais"""
    
    # Determinar modelo baseado na granularidade
    MetricsModel = MetricsDaily if granularity == "daily" else MetricsHourly
    date_field = "date" if granularity == "daily" else "timestamp_hour"
    
    # Construir filtros base
    base_filters = [
        MetricsModel.account_id == account_id,
        getattr(MetricsModel, date_field) >= from_date,
        getattr(MetricsModel, date_field) <= to_date
    ]
    
    if campaign_id:
        base_filters.append(MetricsModel.campaign_id == campaign_id)
    if ad_set_id:
        base_filters.append(MetricsModel.ad_set_id == ad_set_id)
    if ad_id:
        base_filters.append(MetricsModel.ad_id == ad_id)
    if creative_id:
        base_filters.append(MetricsModel.creative_id == creative_id)
    
    # Aplicar breakdowns
    for breakdown in breakdowns:
        if breakdown == "age" and hasattr(MetricsModel, "breakdown_age"):
            base_filters.append(MetricsModel.breakdown_age.isnot(None))
        elif breakdown == "gender" and hasattr(MetricsModel, "breakdown_gender"):
            base_filters.append(MetricsModel.breakdown_gender.isnot(None))
        elif breakdown == "region" and hasattr(MetricsModel, "breakdown_region"):
            base_filters.append(MetricsModel.breakdown_region.isnot(None))
    
    # Agregar métricas do período principal
    main_metrics = db.query(
        func.sum(MetricsModel.impressions).label("impressions"),
        func.sum(MetricsModel.clicks).label("clicks"),
        func.sum(MetricsModel.spend).label("spend"),
        func.avg(MetricsModel.cpm).label("cpm"),
        func.avg(MetricsModel.cpc).label("cpc"),
        func.avg(MetricsModel.ctr).label("ctr"),
        func.sum(MetricsModel.conversions).label("conversions"),
        func.sum(MetricsModel.revenue).label("revenue"),
        func.avg(MetricsModel.roas).label("roas"),
        func.avg(MetricsModel.frequency).label("frequency"),
        func.sum(MetricsModel.reach).label("reach")
    ).filter(and_(*base_filters)).first()
    
    # Calcular KPIs
    kpis = []
    
    if main_metrics.impressions:
        kpis.append(KPICard(
            metric="Impressions",
            value=main_metrics.impressions
        ))
    
    if main_metrics.clicks:
        kpis.append(KPICard(
            metric="Clicks",
            value=main_metrics.clicks
        ))
    
    if main_metrics.spend:
        kpis.append(KPICard(
            metric="Spend",
            value=main_metrics.spend
        ))
    
    if main_metrics.ctr:
        kpis.append(KPICard(
            metric="CTR",
            value=main_metrics.ctr
        ))
    
    if main_metrics.cpc:
        kpis.append(KPICard(
            metric="CPC",
            value=main_metrics.cpc
        ))
    
    if main_metrics.cpm:
        kpis.append(KPICard(
            metric="CPM",
            value=main_metrics.cpm
        ))
    
    if main_metrics.conversions:
        kpis.append(KPICard(
            metric="Conversions",
            value=main_metrics.conversions
        ))
    
    if main_metrics.revenue:
        kpis.append(KPICard(
            metric="Revenue",
            value=main_metrics.revenue
        ))
    
    if main_metrics.roas:
        kpis.append(KPICard(
            metric="ROAS",
            value=main_metrics.roas
        ))
    
    # Calcular CPA se houver conversões
    if main_metrics.conversions and main_metrics.spend:
        cpa = main_metrics.spend / main_metrics.conversions
        kpis.append(KPICard(
            metric="CPA",
            value=cpa
        ))
    
    # Comparação com período anterior se fornecido
    comparison_period = None
    if compare_from and compare_to:
        comparison_filters = [
            MetricsModel.account_id == account_id,
            getattr(MetricsModel, date_field) >= compare_from,
            getattr(MetricsModel, date_field) <= compare_to
        ]
        
        if campaign_id:
            comparison_filters.append(MetricsModel.campaign_id == campaign_id)
        if ad_set_id:
            comparison_filters.append(MetricsModel.ad_set_id == ad_set_id)
        if ad_id:
            comparison_filters.append(MetricsModel.ad_id == ad_id)
        if creative_id:
            comparison_filters.append(MetricsModel.creative_id == creative_id)
        
        comparison_metrics = db.query(
            func.sum(MetricsModel.impressions).label("impressions"),
            func.sum(MetricsModel.clicks).label("clicks"),
            func.sum(MetricsModel.spend).label("spend"),
            func.avg(MetricsModel.cpm).label("cpm"),
            func.avg(MetricsModel.cpc).label("cpc"),
            func.avg(MetricsModel.ctr).label("ctr"),
            func.sum(MetricsModel.conversions).label("conversions"),
            func.sum(MetricsModel.revenue).label("revenue"),
            func.avg(MetricsModel.roas).label("roas")
        ).filter(and_(*comparison_filters)).first()
        
        # Atualizar KPIs com comparação
        for kpi in kpis:
            if kpi.metric == "Impressions" and comparison_metrics.impressions:
                kpi.previous_value = comparison_metrics.impressions
                kpi.change_percent = ((kpi.value - comparison_metrics.impressions) / comparison_metrics.impressions) * 100
                kpi.change_absolute = kpi.value - comparison_metrics.impressions
            elif kpi.metric == "Clicks" and comparison_metrics.clicks:
                kpi.previous_value = comparison_metrics.clicks
                kpi.change_percent = ((kpi.value - comparison_metrics.clicks) / comparison_metrics.clicks) * 100
                kpi.change_absolute = kpi.value - comparison_metrics.clicks
            elif kpi.metric == "Spend" and comparison_metrics.spend:
                kpi.previous_value = comparison_metrics.spend
                kpi.change_percent = ((kpi.value - comparison_metrics.spend) / comparison_metrics.spend) * 100
                kpi.change_absolute = kpi.value - comparison_metrics.spend
            # Adicionar mais comparações conforme necessário
        
        comparison_period = DateRange(from_date=compare_from, to_date=compare_to)
    
    return OverviewResponse(
        kpis=kpis,
        period=DateRange(from_date=from_date, to_date=to_date),
        comparison_period=comparison_period
    )


@router.get("/metrics/table", response_model=PaginatedResponse)
async def get_metrics_table(
    account_id: str = Query(..., description="ID da conta"),
    from_date: datetime = Query(..., alias="from", description="Data inicial"),
    to_date: datetime = Query(..., alias="to", description="Data final"),
    granularity: str = Query("daily", description="daily ou hourly"),
    breakdowns: List[str] = Query(default=[], description="Breakdowns para aplicar"),
    campaign_id: Optional[str] = Query(None, description="ID da campanha"),
    ad_set_id: Optional[str] = Query(None, description="ID do conjunto de anúncios"),
    ad_id: Optional[str] = Query(None, description="ID do anúncio"),
    creative_id: Optional[str] = Query(None, description="ID do criativo"),
    page: int = Query(1, ge=1, description="Página"),
    page_size: int = Query(50, ge=1, le=1000, description="Tamanho da página"),
    sort_by: Optional[str] = Query(None, description="Campo para ordenação"),
    sort_order: str = Query("desc", description="Ordem de classificação"),
    db: Session = Depends(get_db)
):
    """Obter métricas em formato de tabela com paginação"""
    
    # Determinar modelo baseado na granularidade
    MetricsModel = MetricsDaily if granularity == "daily" else MetricsHourly
    date_field = "date" if granularity == "daily" else "timestamp_hour"
    
    # Construir filtros base
    base_filters = [
        MetricsModel.account_id == account_id,
        getattr(MetricsModel, date_field) >= from_date,
        getattr(MetricsModel, date_field) <= to_date
    ]
    
    if campaign_id:
        base_filters.append(MetricsModel.campaign_id == campaign_id)
    if ad_set_id:
        base_filters.append(MetricsModel.ad_set_id == ad_set_id)
    if ad_id:
        base_filters.append(MetricsModel.ad_id == ad_id)
    if creative_id:
        base_filters.append(MetricsModel.creative_id == creative_id)
    
    # Aplicar breakdowns
    for breakdown in breakdowns:
        if breakdown == "age" and hasattr(MetricsModel, "breakdown_age"):
            base_filters.append(MetricsModel.breakdown_age.isnot(None))
        elif breakdown == "gender" and hasattr(MetricsModel, "breakdown_gender"):
            base_filters.append(MetricsModel.breakdown_gender.isnot(None))
        elif breakdown == "region" and hasattr(MetricsModel, "breakdown_region"):
            base_filters.append(MetricsModel.breakdown_region.isnot(None))
    
    # Query base
    query = db.query(MetricsModel).filter(and_(*base_filters))
    
    # Aplicar ordenação
    if sort_by:
        sort_column = getattr(MetricsModel, sort_by, None)
        if sort_column:
            if sort_order == "desc":
                query = query.order_by(sort_column.desc())
            else:
                query = query.order_by(sort_column.asc())
    else:
        # Ordenação padrão por data
        if sort_order == "desc":
            query = query.order_by(getattr(MetricsModel, date_field).desc())
        else:
            query = query.order_by(getattr(MetricsModel, date_field).asc())
    
    # Contar total
    total = query.count()
    
    # Aplicar paginação
    offset = (page - 1) * page_size
    metrics = query.offset(offset).limit(page_size).all()
    
    # Converter para dict
    data = []
    for metric in metrics:
        metric_dict = {
            "id": metric.id,
            "date": getattr(metric, date_field).isoformat(),
            "account_id": metric.account_id,
            "campaign_id": metric.campaign_id,
            "ad_set_id": metric.ad_set_id,
            "ad_id": metric.ad_id,
            "creative_id": metric.creative_id,
            "breakdown_age": metric.breakdown_age,
            "breakdown_gender": metric.breakdown_gender,
            "breakdown_region": metric.breakdown_region,
            "breakdown_placement": metric.breakdown_placement,
            "breakdown_device_platform": metric.breakdown_device_platform,
            "impressions": float(metric.impressions),
            "clicks": float(metric.clicks),
            "spend": float(metric.spend),
            "cpm": float(metric.cpm),
            "cpc": float(metric.cpc),
            "ctr": float(metric.ctr),
            "conversions": float(metric.conversions),
            "revenue": float(metric.revenue),
            "roas": float(metric.roas),
            "frequency": float(metric.frequency),
            "reach": float(metric.reach)
        }
        data.append(metric_dict)
    
    total_pages = (total + page_size - 1) // page_size
    
    return PaginatedResponse(
        data=data,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/metrics/timeseries", response_model=List[TimeSeriesResponse])
async def get_metrics_timeseries(
    account_id: str = Query(..., description="ID da conta"),
    from_date: datetime = Query(..., alias="from", description="Data inicial"),
    to_date: datetime = Query(..., alias="to", description="Data final"),
    granularity: str = Query("daily", description="daily ou hourly"),
    metrics: List[str] = Query(default=[], description="Métricas para retornar"),
    breakdowns: List[str] = Query(default=[], description="Breakdowns para aplicar"),
    campaign_id: Optional[str] = Query(None, description="ID da campanha"),
    ad_set_id: Optional[str] = Query(None, description="ID do conjunto de anúncios"),
    ad_id: Optional[str] = Query(None, description="ID do anúncio"),
    creative_id: Optional[str] = Query(None, description="ID do criativo"),
    db: Session = Depends(get_db)
):
    """Obter séries temporais das métricas"""
    
    # Métricas padrão se não especificadas
    if not metrics:
        metrics = ["impressions", "clicks", "spend", "conversions", "revenue"]
    
    # Determinar modelo baseado na granularidade
    MetricsModel = MetricsDaily if granularity == "daily" else MetricsHourly
    date_field = "date" if granularity == "daily" else "timestamp_hour"
    
    # Construir filtros base
    base_filters = [
        MetricsModel.account_id == account_id,
        getattr(MetricsModel, date_field) >= from_date,
        getattr(MetricsModel, date_field) <= to_date
    ]
    
    if campaign_id:
        base_filters.append(MetricsModel.campaign_id == campaign_id)
    if ad_set_id:
        base_filters.append(MetricsModel.ad_set_id == ad_set_id)
    if ad_id:
        base_filters.append(MetricsModel.ad_id == ad_id)
    if creative_id:
        base_filters.append(MetricsModel.creative_id == creative_id)
    
    # Aplicar breakdowns
    for breakdown in breakdowns:
        if breakdown == "age" and hasattr(MetricsModel, "breakdown_age"):
            base_filters.append(MetricsModel.breakdown_age.isnot(None))
        elif breakdown == "gender" and hasattr(MetricsModel, "breakdown_gender"):
            base_filters.append(MetricsModel.breakdown_gender.isnot(None))
        elif breakdown == "region" and hasattr(MetricsModel, "breakdown_region"):
            base_filters.append(MetricsModel.breakdown_region.isnot(None))
    
    # Agregar por data e breakdowns
    group_by_fields = [getattr(MetricsModel, date_field)]
    
    if "age" in breakdowns and hasattr(MetricsModel, "breakdown_age"):
        group_by_fields.append(MetricsModel.breakdown_age)
    if "gender" in breakdowns and hasattr(MetricsModel, "breakdown_gender"):
        group_by_fields.append(MetricsModel.breakdown_gender)
    if "region" in breakdowns and hasattr(MetricsModel, "breakdown_region"):
        group_by_fields.append(MetricsModel.breakdown_region)
    if "placement" in breakdowns and hasattr(MetricsModel, "breakdown_placement"):
        group_by_fields.append(MetricsModel.breakdown_placement)
    if "device" in breakdowns and hasattr(MetricsModel, "breakdown_device_platform"):
        group_by_fields.append(MetricsModel.breakdown_device_platform)
    
    # Construir query de agregação
    select_fields = group_by_fields.copy()
    
    for metric in metrics:
        if hasattr(MetricsModel, metric):
            if metric in ["impressions", "clicks", "conversions", "reach"]:
                select_fields.append(func.sum(getattr(MetricsModel, metric)).label(metric))
            else:
                select_fields.append(func.avg(getattr(MetricsModel, metric)).label(metric))
    
    # Executar query
    results = db.query(*select_fields).filter(and_(*base_filters)).group_by(*group_by_fields).order_by(getattr(MetricsModel, date_field)).all()
    
    # Organizar dados por métrica
    timeseries_data = {}
    
    for result in results:
        timestamp = getattr(result, date_field)
        
        # Construir breakdowns
        breakdown_data = {}
        if "age" in breakdowns and hasattr(result, "breakdown_age"):
            breakdown_data["age"] = result.breakdown_age
        if "gender" in breakdowns and hasattr(result, "breakdown_gender"):
            breakdown_data["gender"] = result.breakdown_gender
        if "region" in breakdowns and hasattr(result, "breakdown_region"):
            breakdown_data["region"] = result.breakdown_region
        if "placement" in breakdowns and hasattr(result, "breakdown_placement"):
            breakdown_data["placement"] = result.breakdown_placement
        if "device" in breakdowns and hasattr(result, "breakdown_device_platform"):
            breakdown_data["device"] = result.breakdown_device_platform
        
        # Adicionar dados de cada métrica
        for metric in metrics:
            if hasattr(result, metric):
                value = getattr(result, metric)
                if value is not None:
                    if metric not in timeseries_data:
                        timeseries_data[metric] = []
                    
                    timeseries_data[metric].append({
                        "timestamp": timestamp.isoformat(),
                        "value": float(value),
                        "breakdowns": breakdown_data
                    })
    
    # Converter para formato de resposta
    response = []
    for metric, data in timeseries_data.items():
        response.append(TimeSeriesResponse(
            metric=metric,
            data=data
        ))
    
    return response
