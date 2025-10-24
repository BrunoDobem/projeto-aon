"""
Script para popular o banco com dados mock para desenvolvimento
"""
import asyncio
import logging
from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.database import SessionLocal, create_tables
from app.models import (
    Tenant, User, AdAccount, Campaign, AdSet, Ad, Creative,
    MetricsDaily, MetricsHourly, Target, TargetType
)
from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_mock_data():
    """Criar dados mock para desenvolvimento"""
    
    # Criar tabelas se não existirem
    create_tables()
    
    db = SessionLocal()
    
    try:
        # Verificar se já existem dados
        if db.query(AdAccount).first():
            logger.info("Dados já existem no banco. Use --force para recriar.")
            return
        
        logger.info("Criando dados mock...")
        
        # 1. Criar tenant e usuário
        tenant = Tenant(
            name="Tenant Demo",
            slug="demo"
        )
        db.add(tenant)
        db.flush()
        
        user = User(
            email="admin@demo.com",
            role="admin",
            tenant_id=tenant.id,
            is_active=True
        )
        db.add(user)
        
        # 2. Criar contas de anúncios
        accounts = [
            AdAccount(
                id="act_123456789",
                name="Conta Principal",
                business_id="123456789",
                currency="BRL",
                timezone="America/Sao_Paulo",
                is_active=True
            ),
            AdAccount(
                id="act_987654321",
                name="Conta Secundária",
                business_id="987654321",
                currency="USD",
                timezone="America/New_York",
                is_active=True
            )
        ]
        
        for account in accounts:
            db.add(account)
        
        db.flush()
        
        # 3. Criar campanhas
        campaigns = []
        for i, account in enumerate(accounts):
            for j in range(3):
                campaign = Campaign(
                    id=f"camp_{100000 + i * 10 + j}",
                    account_id=account.id,
                    name=f"Campanha {j + 1} - {account.name}",
                    objective="CONVERSIONS" if j % 2 == 0 else "TRAFFIC",
                    status="ACTIVE",
                    created_time=datetime.now() - timedelta(days=30 + j * 5),
                    updated_time=datetime.now() - timedelta(days=j)
                )
                campaigns.append(campaign)
                db.add(campaign)
        
        db.flush()
        
        # 4. Criar conjuntos de anúncios
        ad_sets = []
        for campaign in campaigns:
            for k in range(2):
                ad_set = AdSet(
                    id=f"adset_{200000 + int(campaign.id.split('_')[1]) * 10 + k}",
                    campaign_id=campaign.id,
                    name=f"Conjunto {k + 1} - {campaign.name}",
                    optimization_goal="CONVERSIONS",
                    billing_event="IMPRESSIONS",
                    daily_budget=Decimal("100.00"),
                    start_time=datetime.now() - timedelta(days=30),
                    end_time=None,
                    status="ACTIVE"
                )
                ad_sets.append(ad_set)
                db.add(ad_set)
        
        db.flush()
        
        # 5. Criar anúncios
        ads = []
        for ad_set in ad_sets:
            for l in range(2):
                ad = Ad(
                    id=f"ad_{300000 + int(ad_set.id.split('_')[1]) * 10 + l}",
                    ad_set_id=ad_set.id,
                    name=f"Anúncio {l + 1} - {ad_set.name}",
                    creative_id=f"creative_{400000 + int(ad_set.id.split('_')[1]) * 10 + l}",
                    status="ACTIVE"
                )
                ads.append(ad)
                db.add(ad)
        
        db.flush()
        
        # 6. Criar criativos
        creatives = []
        for ad in ads:
            creative = Creative(
                id=ad.creative_id,
                account_id=next(acc for acc in accounts if acc.id in ad.ad_set_id),
                name=f"Criativo {ad.name}",
                thumbnail_url="https://via.placeholder.com/300x200",
                primary_text=f"Texto principal do {ad.name}",
                headline=f"Headline do {ad.name}",
                call_to_action="SAIBA_MAIS"
            )
            creatives.append(creative)
            db.add(creative)
        
        db.flush()
        
        # 7. Criar métricas diárias (últimos 30 dias)
        logger.info("Criando métricas diárias...")
        for account in accounts:
            for day in range(30):
                date = datetime.now() - timedelta(days=day)
                
                # Métricas agregadas por conta
                daily_metrics = MetricsDaily(
                    date=date,
                    account_id=account.id,
                    impressions=1000 + (day * 50),
                    clicks=50 + (day * 2),
                    spend=Decimal("50.00") + Decimal(str(day * 2)),
                    cpm=Decimal("5.00"),
                    cpc=Decimal("1.00"),
                    ctr=Decimal("0.05"),
                    conversions=5 + day,
                    revenue=Decimal("100.00") + Decimal(str(day * 5)),
                    roas=Decimal("2.00"),
                    frequency=Decimal("1.5"),
                    reach=800 + (day * 40)
                )
                db.add(daily_metrics)
                
                # Métricas por campanha
                for campaign in [c for c in campaigns if c.account_id == account.id]:
                    campaign_metrics = MetricsDaily(
                        date=date,
                        account_id=account.id,
                        campaign_id=campaign.id,
                        impressions=500 + (day * 25),
                        clicks=25 + day,
                        spend=Decimal("25.00") + Decimal(str(day)),
                        cpm=Decimal("5.00"),
                        cpc=Decimal("1.00"),
                        ctr=Decimal("0.05"),
                        conversions=2 + (day // 2),
                        revenue=Decimal("50.00") + Decimal(str(day * 2)),
                        roas=Decimal("2.00"),
                        frequency=Decimal("1.5"),
                        reach=400 + (day * 20)
                    )
                    db.add(campaign_metrics)
                    
                    # Métricas com breakdowns
                    for age_group in ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]:
                        for gender in ["male", "female"]:
                            breakdown_metrics = MetricsDaily(
                                date=date,
                                account_id=account.id,
                                campaign_id=campaign.id,
                                breakdown_age=age_group,
                                breakdown_gender=gender,
                                impressions=100 + (day * 5),
                                clicks=5 + (day // 3),
                                spend=Decimal("5.00") + Decimal(str(day * 0.2)),
                                cpm=Decimal("5.00"),
                                cpc=Decimal("1.00"),
                                ctr=Decimal("0.05"),
                                conversions=1 if day % 3 == 0 else 0,
                                revenue=Decimal("10.00") + Decimal(str(day * 0.4)),
                                roas=Decimal("2.00"),
                                frequency=Decimal("1.5"),
                                reach=80 + (day * 4)
                            )
                            db.add(breakdown_metrics)
        
        # 8. Criar métricas horárias (últimas 24 horas)
        logger.info("Criando métricas horárias...")
        for account in accounts:
            for hour in range(24):
                timestamp = datetime.now() - timedelta(hours=hour)
                
                hourly_metrics = MetricsHourly(
                    timestamp_hour=timestamp,
                    account_id=account.id,
                    impressions=50 + (hour * 2),
                    clicks=2 + (hour // 2),
                    spend=Decimal("2.00") + Decimal(str(hour * 0.1)),
                    cpm=Decimal("5.00"),
                    cpc=Decimal("1.00"),
                    ctr=Decimal("0.05"),
                    conversions=1 if hour % 6 == 0 else 0,
                    revenue=Decimal("5.00") + Decimal(str(hour * 0.2)),
                    roas=Decimal("2.00"),
                    frequency=Decimal("1.5"),
                    reach=40 + hour
                )
                db.add(hourly_metrics)
        
        # 9. Criar targets
        targets = [
            Target(
                account_id=accounts[0].id,
                target_type=TargetType.CPA,
                target_value=Decimal("10.00"),
                effective_from=datetime.now() - timedelta(days=30),
                effective_to=None,
                is_active=True
            ),
            Target(
                account_id=accounts[0].id,
                campaign_id=campaigns[0].id,
                target_type=TargetType.ROAS,
                target_value=Decimal("3.00"),
                effective_from=datetime.now() - timedelta(days=15),
                effective_to=None,
                is_active=True
            ),
            Target(
                account_id=accounts[1].id,
                target_type=TargetType.CTR,
                target_value=Decimal("0.08"),
                effective_from=datetime.now() - timedelta(days=7),
                effective_to=None,
                is_active=True
            )
        ]
        
        for target in targets:
            db.add(target)
        
        # Commit todas as alterações
        db.commit()
        logger.info("Dados mock criados com sucesso!")
        
        # Estatísticas
        stats = {
            "accounts": db.query(AdAccount).count(),
            "campaigns": db.query(Campaign).count(),
            "ad_sets": db.query(AdSet).count(),
            "ads": db.query(Ad).count(),
            "creatives": db.query(Creative).count(),
            "daily_metrics": db.query(MetricsDaily).count(),
            "hourly_metrics": db.query(MetricsHourly).count(),
            "targets": db.query(Target).count()
        }
        
        logger.info(f"Estatísticas: {stats}")
        
    except Exception as e:
        logger.error(f"Erro ao criar dados mock: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def clear_data():
    """Limpar todos os dados do banco"""
    db = SessionLocal()
    
    try:
        logger.info("Limpando dados existentes...")
        
        # Deletar em ordem para respeitar foreign keys
        db.query(MetricsHourly).delete()
        db.query(MetricsDaily).delete()
        db.query(Target).delete()
        db.query(Ad).delete()
        db.query(AdSet).delete()
        db.query(Campaign).delete()
        db.query(Creative).delete()
        db.query(AdAccount).delete()
        db.query(User).delete()
        db.query(Tenant).delete()
        
        db.commit()
        logger.info("Dados limpos com sucesso!")
        
    except Exception as e:
        logger.error(f"Erro ao limpar dados: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import sys
    
    if "--force" in sys.argv:
        clear_data()
    
    create_mock_data()
