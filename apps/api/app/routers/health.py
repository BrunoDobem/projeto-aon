"""
Endpoint de health check
"""
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import HealthResponse
from app.config import settings

router = APIRouter()


@router.get("/healthz", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_db)):
    """Verificar status da API e dependências"""
    
    # Verificar conexão com banco de dados
    db_status = "healthy"
    try:
        db.execute("SELECT 1")
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
    
    # Verificar Redis (se configurado)
    redis_status = "not_configured"
    if settings.redis_url:
        try:
            import redis
            r = redis.from_url(settings.redis_url)
            r.ping()
            redis_status = "healthy"
        except Exception as e:
            redis_status = f"unhealthy: {str(e)}"
    
    # Status geral
    overall_status = "healthy" if db_status == "healthy" else "unhealthy"
    
    return HealthResponse(
        status=overall_status,
        timestamp=datetime.utcnow(),
        version=settings.version,
        dependencies={
            "database": db_status,
            "redis": redis_status
        }
    )
