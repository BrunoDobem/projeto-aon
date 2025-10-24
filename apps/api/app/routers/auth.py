"""
Endpoints de autenticação e OAuth
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import MetaOAuthStartRequest, MetaOAuthCallbackRequest, MetaOAuthResponse
from app.config import settings

router = APIRouter()


@router.post("/auth/meta/oauth/start", response_model=MetaOAuthResponse)
async def start_meta_oauth(
    request: MetaOAuthStartRequest,
    db: Session = Depends(get_db)
):
    """Iniciar processo de OAuth com Meta"""
    
    if not settings.meta_app_id:
        return MetaOAuthResponse(
            success=False,
            message="Meta App ID não configurado. Configure META_APP_ID no arquivo .env"
        )
    
    # TODO: Implementar fluxo OAuth real
    # Por enquanto, retornar URL de autorização mock
    auth_url = f"https://www.facebook.com/v18.0/dialog/oauth?client_id={settings.meta_app_id}&redirect_uri=http://localhost:8000/auth/meta/oauth/callback&scope=ads_read&state={request.tenant_id}"
    
    return MetaOAuthResponse(
        success=True,
        message=f"Redirecione para: {auth_url}",
        account_id=None
    )


@router.post("/auth/meta/oauth/callback", response_model=MetaOAuthResponse)
async def handle_meta_oauth_callback(
    request: MetaOAuthCallbackRequest,
    db: Session = Depends(get_db)
):
    """Processar callback do OAuth da Meta"""
    
    if not settings.meta_app_id or not settings.meta_app_secret:
        return MetaOAuthResponse(
            success=False,
            message="Credenciais da Meta não configuradas"
        )
    
    # TODO: Implementar troca de código por access token
    # TODO: Armazenar tokens criptografados na tabela api_credentials
    # TODO: Validar state parameter
    
    return MetaOAuthResponse(
        success=True,
        message="OAuth processado com sucesso (implementação mock)",
        account_id="act_123456789"  # Mock account ID
    )


@router.get("/auth/meta/accounts")
async def get_meta_accounts(
    tenant_id: int,
    db: Session = Depends(get_db)
):
    """Obter contas da Meta conectadas para um tenant"""
    
    from app.models import ApiCredential, AdAccount
    
    # Buscar credenciais ativas do tenant
    credentials = db.query(ApiCredential).filter(
        ApiCredential.tenant_id == tenant_id,
        ApiCredential.provider == "META"
    ).first()
    
    if not credentials:
        return {
            "accounts": [],
            "message": "Nenhuma conta da Meta conectada"
        }
    
    # Buscar contas ativas
    accounts = db.query(AdAccount).filter(AdAccount.is_active == True).all()
    
    return {
        "accounts": [
            {
                "id": account.id,
                "name": account.name,
                "currency": account.currency,
                "timezone": account.timezone
            }
            for account in accounts
        ]
    }
