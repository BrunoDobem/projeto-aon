"""
Endpoints para gerenciamento de targets e alertas
"""
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Target, TargetType
from app.schemas import TargetCreate, TargetResponse

router = APIRouter()


@router.post("/targets", response_model=TargetResponse)
async def create_target(
    target: TargetCreate,
    db: Session = Depends(get_db)
):
    """Criar novo target"""
    
    # Validar se pelo menos um ID foi fornecido
    if not any([target.account_id, target.campaign_id, target.ad_set_id]):
        raise HTTPException(
            status_code=400,
            detail="Pelo menos um ID (account, campaign ou ad_set) deve ser fornecido"
        )
    
    # Criar target
    new_target = Target(
        account_id=target.account_id,
        campaign_id=target.campaign_id,
        ad_set_id=target.ad_set_id,
        target_type=TargetType(target.target_type),
        target_value=target.target_value,
        effective_from=target.effective_from,
        effective_to=target.effective_to,
        is_active=True
    )
    
    db.add(new_target)
    db.commit()
    db.refresh(new_target)
    
    return TargetResponse(
        id=new_target.id,
        account_id=new_target.account_id,
        campaign_id=new_target.campaign_id,
        ad_set_id=new_target.ad_set_id,
        target_type=new_target.target_type.value,
        target_value=new_target.target_value,
        effective_from=new_target.effective_from,
        effective_to=new_target.effective_to,
        is_active=new_target.is_active,
        created_at=new_target.created_at
    )


@router.get("/targets", response_model=List[TargetResponse])
async def get_targets(
    account_id: Optional[str] = Query(None, description="Filtrar por conta"),
    campaign_id: Optional[str] = Query(None, description="Filtrar por campanha"),
    ad_set_id: Optional[str] = Query(None, description="Filtrar por conjunto de anúncios"),
    is_active: Optional[bool] = Query(None, description="Filtrar por status ativo"),
    db: Session = Depends(get_db)
):
    """Listar targets com filtros opcionais"""
    
    query = db.query(Target)
    
    if account_id:
        query = query.filter(Target.account_id == account_id)
    if campaign_id:
        query = query.filter(Target.campaign_id == campaign_id)
    if ad_set_id:
        query = query.filter(Target.ad_set_id == ad_set_id)
    if is_active is not None:
        query = query.filter(Target.is_active == is_active)
    
    targets = query.order_by(Target.created_at.desc()).all()
    
    return [
        TargetResponse(
            id=target.id,
            account_id=target.account_id,
            campaign_id=target.campaign_id,
            ad_set_id=target.ad_set_id,
            target_type=target.target_type.value,
            target_value=target.target_value,
            effective_from=target.effective_from,
            effective_to=target.effective_to,
            is_active=target.is_active,
            created_at=target.created_at
        )
        for target in targets
    ]


@router.get("/targets/{target_id}", response_model=TargetResponse)
async def get_target(
    target_id: int,
    db: Session = Depends(get_db)
):
    """Obter target específico"""
    
    target = db.query(Target).filter(Target.id == target_id).first()
    
    if not target:
        raise HTTPException(status_code=404, detail="Target não encontrado")
    
    return TargetResponse(
        id=target.id,
        account_id=target.account_id,
        campaign_id=target.campaign_id,
        ad_set_id=target.ad_set_id,
        target_type=target.target_type.value,
        target_value=target.target_value,
        effective_from=target.effective_from,
        effective_to=target.effective_to,
        is_active=target.is_active,
        created_at=target.created_at
    )


@router.put("/targets/{target_id}", response_model=TargetResponse)
async def update_target(
    target_id: int,
    target_update: TargetCreate,
    db: Session = Depends(get_db)
):
    """Atualizar target"""
    
    target = db.query(Target).filter(Target.id == target_id).first()
    
    if not target:
        raise HTTPException(status_code=404, detail="Target não encontrado")
    
    # Atualizar campos
    target.account_id = target_update.account_id
    target.campaign_id = target_update.campaign_id
    target.ad_set_id = target_update.ad_set_id
    target.target_type = TargetType(target_update.target_type)
    target.target_value = target_update.target_value
    target.effective_from = target_update.effective_from
    target.effective_to = target_update.effective_to
    target.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(target)
    
    return TargetResponse(
        id=target.id,
        account_id=target.account_id,
        campaign_id=target.campaign_id,
        ad_set_id=target.ad_set_id,
        target_type=target.target_type.value,
        target_value=target.target_value,
        effective_from=target.effective_from,
        effective_to=target.effective_to,
        is_active=target.is_active,
        created_at=target.created_at
    )


@router.delete("/targets/{target_id}")
async def delete_target(
    target_id: int,
    db: Session = Depends(get_db)
):
    """Deletar target"""
    
    target = db.query(Target).filter(Target.id == target_id).first()
    
    if not target:
        raise HTTPException(status_code=404, detail="Target não encontrado")
    
    db.delete(target)
    db.commit()
    
    return {"message": "Target deletado com sucesso"}


@router.post("/targets/{target_id}/toggle")
async def toggle_target(
    target_id: int,
    db: Session = Depends(get_db)
):
    """Ativar/desativar target"""
    
    target = db.query(Target).filter(Target.id == target_id).first()
    
    if not target:
        raise HTTPException(status_code=404, detail="Target não encontrado")
    
    target.is_active = not target.is_active
    target.updated_at = datetime.utcnow()
    
    db.commit()
    
    return {
        "message": f"Target {'ativado' if target.is_active else 'desativado'} com sucesso",
        "is_active": target.is_active
    }


@router.get("/alerts/evaluate")
async def evaluate_alerts(
    account_id: str = Query(..., description="ID da conta"),
    db: Session = Depends(get_db)
):
    """Avaliar alertas baseados nos targets"""
    
    # TODO: Implementar lógica de avaliação de alertas
    # Por enquanto, retornar estrutura mock
    
    return {
        "account_id": account_id,
        "evaluated_at": datetime.utcnow().isoformat(),
        "alerts": [
            {
                "target_id": 1,
                "target_type": "CPA",
                "target_value": 10.0,
                "current_value": 15.0,
                "status": "exceeded",
                "message": "CPA atual (15.0) excede o target (10.0)"
            }
        ]
    }
