"""
API principal do sistema de analytics de Meta Ads
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import structlog

from app.config import settings
from app.database import create_tables
from app.routers import health, metrics, ingestion, auth, targets

# Configurar logging estruturado
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerenciar ciclo de vida da aplicação"""
    # Startup
    logger.info("Iniciando aplicação", version=settings.version)
    
    # Criar tabelas se não existirem
    try:
        create_tables()
        logger.info("Tabelas do banco de dados verificadas/criadas")
    except Exception as e:
        logger.error("Erro ao criar tabelas", error=str(e))
        raise
    
    yield
    
    # Shutdown
    logger.info("Encerrando aplicação")


# Criar aplicação FastAPI
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="API para analytics de campanhas Meta Ads",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configurar middleware de hosts confiáveis
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]  # Em produção, especificar hosts específicos
)


# Middleware de logging de requests
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log de requests com correlação de ID"""
    import uuid
    request_id = str(uuid.uuid4())
    
    # Adicionar request_id ao contexto
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(request_id=request_id)
    
    logger.info(
        "Request iniciado",
        method=request.method,
        url=str(request.url),
        client_ip=request.client.host if request.client else None
    )
    
    try:
        response = await call_next(request)
        
        logger.info(
            "Request finalizado",
            status_code=response.status_code,
            response_time_ms=0  # TODO: Implementar medição de tempo
        )
        
        # Adicionar request_id ao header de resposta
        response.headers["X-Request-ID"] = request_id
        
        return response
        
    except Exception as e:
        logger.error(
            "Erro no request",
            error=str(e),
            exc_info=True
        )
        raise


# Handler de exceções global
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handler global para exceções não tratadas"""
    logger.error(
        "Exceção não tratada",
        error=str(exc),
        exc_info=True,
        method=request.method,
        url=str(request.url)
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Erro interno do servidor",
            "request_id": getattr(request.state, "request_id", None)
        }
    )


# Incluir routers
app.include_router(health.router, tags=["Health"])
app.include_router(metrics.router, prefix="/api/v1", tags=["Metrics"])
app.include_router(ingestion.router, prefix="/api/v1", tags=["Ingestion"])
app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(targets.router, prefix="/api/v1", tags=["Targets"])


# Endpoint raiz
@app.get("/")
async def root():
    """Endpoint raiz da API"""
    return {
        "message": "Meta Ads Analytics API",
        "version": settings.version,
        "docs": "/docs",
        "health": "/healthz"
    }


# Endpoint de informações da API
@app.get("/info")
async def api_info():
    """Informações da API"""
    return {
        "name": settings.app_name,
        "version": settings.version,
        "environment": "development" if settings.debug else "production",
        "database_url": settings.database_url.split("@")[-1] if "@" in settings.database_url else "configured",
        "meta_configured": bool(settings.meta_app_id and settings.meta_app_secret),
        "redis_configured": bool(settings.redis_url)
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
