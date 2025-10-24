"""
ETL para processamento de dados da Meta Ads
"""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AdAccount
from .fetch_insights import MetaInsightsFetcher

logger = logging.getLogger(__name__)


class MetaETL:
    """Classe para operações ETL da Meta Ads"""
    
    def __init__(self, db: Session, access_token: Optional[str] = None):
        self.db = db
        self.fetcher = MetaInsightsFetcher(db, access_token)
    
    async def backfill(
        self,
        account_id: str,
        start_date: datetime,
        end_date: datetime,
        levels: List[str] = None,
        breakdowns: List[str] = None,
        granularity: str = "daily"
    ) -> Dict[str, int]:
        """Executar backfill de dados para um período específico"""
        logger.info(f"Iniciando backfill para conta {account_id} de {start_date} a {end_date}")
        
        try:
            # Verificar se a conta existe
            account = self.db.query(AdAccount).filter(AdAccount.id == account_id).first()
            if not account:
                # Criar conta se não existir (modo mock)
                account = AdAccount(
                    id=account_id,
                    name=f"Conta {account_id}",
                    currency="BRL",
                    timezone="America/Sao_Paulo"
                )
                self.db.add(account)
                self.db.commit()
            
            # Executar backfill
            results = await self.fetcher.fetch_and_store_insights(
                account_id, start_date, end_date, levels, breakdowns, granularity
            )
            
            logger.info(f"Backfill concluído: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Erro no backfill: {e}")
            self.db.rollback()
            raise
    
    async def sync_latest(
        self,
        account_id: str,
        levels: List[str] = None,
        breakdowns: List[str] = None
    ) -> Dict[str, int]:
        """Sincronizar dados mais recentes (últimas 24 horas)"""
        logger.info(f"Sincronizando dados mais recentes para conta {account_id}")
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=1)
        
        return await self.backfill(
            account_id, start_date, end_date, levels, breakdowns, "daily"
        )
    
    async def sync_hourly_latest(
        self,
        account_id: str,
        levels: List[str] = None,
        breakdowns: List[str] = None
    ) -> Dict[str, int]:
        """Sincronizar dados horários mais recentes (últimas 24 horas)"""
        logger.info(f"Sincronizando dados horários para conta {account_id}")
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=1)
        
        return await self.backfill(
            account_id, start_date, end_date, levels, breakdowns, "hourly"
        )
    
    def get_accounts(self) -> List[AdAccount]:
        """Obter todas as contas ativas"""
        return self.db.query(AdAccount).filter(AdAccount.is_active == True).all()
    
    async def process_all_accounts(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        levels: List[str] = None,
        breakdowns: List[str] = None,
        granularity: str = "daily"
    ) -> Dict[str, Dict[str, int]]:
        """Processar todas as contas ativas"""
        if start_date is None:
            start_date = datetime.now() - timedelta(days=7)
        if end_date is None:
            end_date = datetime.now()
        
        accounts = self.get_accounts()
        results = {}
        
        for account in accounts:
            try:
                account_results = await self.backfill(
                    account.id, start_date, end_date, levels, breakdowns, granularity
                )
                results[account.id] = account_results
            except Exception as e:
                logger.error(f"Erro ao processar conta {account.id}: {e}")
                results[account.id] = {"error": str(e)}
        
        return results


# Funções de conveniência para uso em endpoints
async def run_backfill(
    account_id: str,
    start_date: datetime,
    end_date: datetime,
    levels: List[str] = None,
    breakdowns: List[str] = None,
    granularity: str = "daily",
    access_token: Optional[str] = None
) -> Dict[str, int]:
    """Executar backfill para uma conta específica"""
    db = next(get_db())
    etl = MetaETL(db, access_token)
    return await etl.backfill(account_id, start_date, end_date, levels, breakdowns, granularity)


async def run_sync_latest(
    account_id: str,
    levels: List[str] = None,
    breakdowns: List[str] = None,
    access_token: Optional[str] = None
) -> Dict[str, int]:
    """Sincronizar dados mais recentes para uma conta"""
    db = next(get_db())
    etl = MetaETL(db, access_token)
    return await etl.sync_latest(account_id, levels, breakdowns)


async def run_sync_hourly_latest(
    account_id: str,
    levels: List[str] = None,
    breakdowns: List[str] = None,
    access_token: Optional[str] = None
) -> Dict[str, int]:
    """Sincronizar dados horários mais recentes para uma conta"""
    db = next(get_db())
    etl = MetaETL(db, access_token)
    return await etl.sync_hourly_latest(account_id, levels, breakdowns)
