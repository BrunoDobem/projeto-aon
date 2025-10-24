"""
Endpoints para ingestão de dados
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import BackfillRequest, SyncLatestRequest
from ingestion.meta.etl import run_backfill, run_sync_latest, run_sync_hourly_latest

router = APIRouter()


@router.post("/ingestion/meta/backfill")
async def backfill_meta_data(
    request: BackfillRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Executar backfill de dados da Meta para um período específico"""
    
    try:
        # Executar backfill em background
        result = await run_backfill(
            account_id=request.account_id,
            start_date=request.from_date,
            end_date=request.to_date,
            levels=request.levels,
            breakdowns=request.breakdowns,
            granularity=request.granularity
        )
        
        return {
            "success": True,
            "message": "Backfill iniciado com sucesso",
            "results": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro no backfill: {str(e)}")


@router.post("/ingestion/meta/sync-latest")
async def sync_latest_meta_data(
    request: SyncLatestRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Sincronizar dados mais recentes da Meta"""
    
    try:
        # Executar sincronização em background
        result = await run_sync_latest(
            account_id=request.account_id,
            levels=request.levels,
            breakdowns=request.breakdowns
        )
        
        return {
            "success": True,
            "message": "Sincronização iniciada com sucesso",
            "results": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na sincronização: {str(e)}")


@router.post("/ingestion/meta/sync-hourly-latest")
async def sync_hourly_latest_meta_data(
    request: SyncLatestRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Sincronizar dados horários mais recentes da Meta"""
    
    try:
        # Executar sincronização horária em background
        result = await run_sync_hourly_latest(
            account_id=request.account_id,
            levels=request.levels,
            breakdowns=request.breakdowns
        )
        
        return {
            "success": True,
            "message": "Sincronização horária iniciada com sucesso",
            "results": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na sincronização horária: {str(e)}")


@router.get("/ingestion/status/{account_id}")
async def get_ingestion_status(
    account_id: str,
    db: Session = Depends(get_db)
):
    """Obter status da ingestão para uma conta"""
    
    from app.models import MetricsDaily, MetricsHourly
    
    # Verificar dados diários mais recentes
    latest_daily = db.query(MetricsDaily).filter(
        MetricsDaily.account_id == account_id
    ).order_by(MetricsDaily.date.desc()).first()
    
    # Verificar dados horários mais recentes
    latest_hourly = db.query(MetricsHourly).filter(
        MetricsHourly.account_id == account_id
    ).order_by(MetricsHourly.timestamp_hour.desc()).first()
    
    return {
        "account_id": account_id,
        "latest_daily_data": latest_daily.date.isoformat() if latest_daily else None,
        "latest_hourly_data": latest_hourly.timestamp_hour.isoformat() if latest_hourly else None,
        "total_daily_records": db.query(MetricsDaily).filter(
            MetricsDaily.account_id == account_id
        ).count(),
        "total_hourly_records": db.query(MetricsHourly).filter(
            MetricsHourly.account_id == account_id
        ).count()
    }
