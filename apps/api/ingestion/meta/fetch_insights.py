"""
Funções para buscar insights da Meta Marketing API
"""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

from sqlalchemy.orm import Session

from app.models import AdAccount, Campaign, AdSet, Ad, Creative, MetricsDaily, MetricsHourly
from .client import MetaAdsClient

logger = logging.getLogger(__name__)


class MetaInsightsFetcher:
    """Classe para buscar e processar insights da Meta"""
    
    def __init__(self, db: Session, access_token: Optional[str] = None):
        self.db = db
        self.client = MetaAdsClient(access_token)
    
    async def fetch_and_store_insights(
        self,
        account_id: str,
        start_date: datetime,
        end_date: datetime,
        levels: List[str] = None,
        breakdowns: List[str] = None,
        granularity: str = "daily"
    ) -> Dict[str, int]:
        """Buscar e armazenar insights para uma conta"""
        if levels is None:
            levels = ["campaign", "adset", "ad", "creative"]
        
        if breakdowns is None:
            breakdowns = ["age", "gender", "region", "publisher_platform", "device_platform"]
        
        results = {
            "campaigns_processed": 0,
            "ad_sets_processed": 0,
            "ads_processed": 0,
            "creatives_processed": 0,
            "metrics_stored": 0
        }
        
        try:
            # Buscar campanhas da conta
            campaigns_data = await self.client.get_campaigns(account_id)
            
            for campaign_data in campaigns_data:
                # Salvar/atualizar campanha
                campaign = self._upsert_campaign(account_id, campaign_data)
                results["campaigns_processed"] += 1
                
                # Buscar insights da campanha
                if "campaign" in levels:
                    await self._fetch_object_insights(
                        campaign.id, "campaign", start_date, end_date, 
                        breakdowns, granularity, account_id
                    )
                    results["metrics_stored"] += 1
                
                # Buscar conjuntos de anúncios
                if "adset" in levels or "ad" in levels or "creative" in levels:
                    ad_sets_data = await self.client.get_ad_sets(campaign.id)
                    
                    for ad_set_data in ad_sets_data:
                        # Salvar/atualizar conjunto
                        ad_set = self._upsert_ad_set(campaign.id, ad_set_data)
                        results["ad_sets_processed"] += 1
                        
                        # Buscar insights do conjunto
                        if "adset" in levels:
                            await self._fetch_object_insights(
                                ad_set.id, "adset", start_date, end_date,
                                breakdowns, granularity, account_id, campaign.id
                            )
                            results["metrics_stored"] += 1
                        
                        # Buscar anúncios
                        if "ad" in levels or "creative" in levels:
                            ads_data = await self.client.get_ads(ad_set.id)
                            
                            for ad_data in ads_data:
                                # Salvar/atualizar anúncio
                                ad = self._upsert_ad(ad_set.id, ad_data)
                                results["ads_processed"] += 1
                                
                                # Buscar insights do anúncio
                                if "ad" in levels:
                                    await self._fetch_object_insights(
                                        ad.id, "ad", start_date, end_date,
                                        breakdowns, granularity, account_id, 
                                        campaign.id, ad_set.id
                                    )
                                    results["metrics_stored"] += 1
                                
                                # Buscar criativo se disponível
                                if "creative" in levels and ad_data.get("creative", {}).get("id"):
                                    creative_id = ad_data["creative"]["id"]
                                    creative = self._upsert_creative(account_id, creative_id, ad_data)
                                    results["creatives_processed"] += 1
                                    
                                    await self._fetch_object_insights(
                                        creative_id, "creative", start_date, end_date,
                                        breakdowns, granularity, account_id,
                                        campaign.id, ad_set.id, ad.id
                                    )
                                    results["metrics_stored"] += 1
            
            self.db.commit()
            logger.info(f"Insights processados para conta {account_id}: {results}")
            
        except Exception as e:
            logger.error(f"Erro ao processar insights da conta {account_id}: {e}")
            self.db.rollback()
            raise
        
        return results
    
    async def _fetch_object_insights(
        self,
        object_id: str,
        level: str,
        start_date: datetime,
        end_date: datetime,
        breakdowns: List[str],
        granularity: str,
        account_id: str,
        campaign_id: Optional[str] = None,
        ad_set_id: Optional[str] = None,
        ad_id: Optional[str] = None
    ):
        """Buscar insights para um objeto específico"""
        time_increment = 1 if granularity == "daily" else 1
        
        insights_data = await self.client.get_insights(
            object_id, level, start_date, end_date, breakdowns, time_increment
        )
        
        for insight in insights_data:
            self._store_insight(
                insight, account_id, campaign_id, ad_set_id, ad_id, granularity
            )
    
    def _store_insight(
        self,
        insight: Dict[str, Any],
        account_id: str,
        campaign_id: Optional[str],
        ad_set_id: Optional[str],
        ad_id: Optional[str],
        granularity: str
    ):
        """Armazenar insight no banco de dados"""
        # Determinar a data/hora do insight
        if granularity == "daily":
            date_value = datetime.strptime(insight["date_start"], "%Y-%m-%d")
            model_class = MetricsDaily
            date_field = "date"
        else:
            date_value = datetime.strptime(insight["date_start"], "%Y-%m-%d")
            model_class = MetricsHourly
            date_field = "timestamp_hour"
        
        # Extrair breakdowns
        breakdown_age = insight.get("age")
        breakdown_gender = insight.get("gender")
        breakdown_region = insight.get("region")
        breakdown_placement = insight.get("publisher_platform")
        breakdown_device = insight.get("device_platform")
        
        # Criar ou atualizar métrica
        metric_data = {
            date_field: date_value,
            "account_id": account_id,
            "campaign_id": campaign_id,
            "ad_set_id": ad_set_id,
            "ad_id": ad_id,
            "breakdown_age": breakdown_age,
            "breakdown_gender": breakdown_gender,
            "breakdown_region": breakdown_region,
            "breakdown_placement": breakdown_placement,
            "breakdown_device_platform": breakdown_device,
            "impressions": int(insight.get("impressions", 0)),
            "clicks": int(insight.get("clicks", 0)),
            "spend": float(insight.get("spend", 0)),
            "cpm": float(insight.get("cpm", 0)),
            "cpc": float(insight.get("cpc", 0)),
            "ctr": float(insight.get("ctr", 0)),
            "conversions": int(insight.get("conversions", 0)),
            "revenue": float(insight.get("revenue", 0)),
            "roas": float(insight.get("roas", 0)),
            "frequency": float(insight.get("frequency", 0)),
            "reach": int(insight.get("reach", 0))
        }
        
        # Verificar se já existe
        existing = self.db.query(model_class).filter(
            getattr(model_class, date_field) == date_value,
            model_class.account_id == account_id,
            model_class.campaign_id == campaign_id,
            model_class.ad_set_id == ad_set_id,
            model_class.ad_id == ad_id,
            model_class.breakdown_age == breakdown_age,
            model_class.breakdown_gender == breakdown_gender,
            model_class.breakdown_region == breakdown_region,
            model_class.breakdown_placement == breakdown_placement,
            model_class.breakdown_device_platform == breakdown_device
        ).first()
        
        if existing:
            # Atualizar métricas existentes
            for key, value in metric_data.items():
                if key != date_field:  # Não atualizar a data
                    setattr(existing, key, value)
        else:
            # Criar nova métrica
            new_metric = model_class(**metric_data)
            self.db.add(new_metric)
    
    def _upsert_campaign(self, account_id: str, campaign_data: Dict[str, Any]) -> Campaign:
        """Criar ou atualizar campanha"""
        campaign = self.db.query(Campaign).filter(Campaign.id == campaign_data["id"]).first()
        
        if not campaign:
            campaign = Campaign(
                id=campaign_data["id"],
                account_id=account_id,
                name=campaign_data["name"],
                objective=campaign_data["objective"],
                status=campaign_data["status"],
                created_time=datetime.fromisoformat(campaign_data["created_time"].replace("Z", "+00:00")),
                updated_time=datetime.fromisoformat(campaign_data["updated_time"].replace("Z", "+00:00"))
            )
            self.db.add(campaign)
        else:
            campaign.name = campaign_data["name"]
            campaign.objective = campaign_data["objective"]
            campaign.status = campaign_data["status"]
            campaign.updated_time = datetime.fromisoformat(campaign_data["updated_time"].replace("Z", "+00:00"))
        
        return campaign
    
    def _upsert_ad_set(self, campaign_id: str, ad_set_data: Dict[str, Any]) -> AdSet:
        """Criar ou atualizar conjunto de anúncios"""
        ad_set = self.db.query(AdSet).filter(AdSet.id == ad_set_data["id"]).first()
        
        if not ad_set:
            ad_set = AdSet(
                id=ad_set_data["id"],
                campaign_id=campaign_id,
                name=ad_set_data["name"],
                optimization_goal=ad_set_data.get("optimization_goal"),
                billing_event=ad_set_data.get("billing_event"),
                daily_budget=float(ad_set_data.get("daily_budget", 0)) if ad_set_data.get("daily_budget") else None,
                start_time=datetime.fromisoformat(ad_set_data["start_time"].replace("Z", "+00:00")) if ad_set_data.get("start_time") else None,
                end_time=datetime.fromisoformat(ad_set_data["end_time"].replace("Z", "+00:00")) if ad_set_data.get("end_time") else None,
                status=ad_set_data["status"]
            )
            self.db.add(ad_set)
        else:
            ad_set.name = ad_set_data["name"]
            ad_set.optimization_goal = ad_set_data.get("optimization_goal")
            ad_set.billing_event = ad_set_data.get("billing_event")
            ad_set.daily_budget = float(ad_set_data.get("daily_budget", 0)) if ad_set_data.get("daily_budget") else None
            ad_set.status = ad_set_data["status"]
        
        return ad_set
    
    def _upsert_ad(self, ad_set_id: str, ad_data: Dict[str, Any]) -> Ad:
        """Criar ou atualizar anúncio"""
        ad = self.db.query(Ad).filter(Ad.id == ad_data["id"]).first()
        
        if not ad:
            ad = Ad(
                id=ad_data["id"],
                ad_set_id=ad_set_id,
                name=ad_data["name"],
                creative_id=ad_data.get("creative", {}).get("id"),
                status=ad_data["status"]
            )
            self.db.add(ad)
        else:
            ad.name = ad_data["name"]
            ad.creative_id = ad_data.get("creative", {}).get("id")
            ad.status = ad_data["status"]
        
        return ad
    
    def _upsert_creative(self, account_id: str, creative_id: str, ad_data: Dict[str, Any]) -> Creative:
        """Criar ou atualizar criativo"""
        creative = self.db.query(Creative).filter(Creative.id == creative_id).first()
        
        if not creative:
            creative = Creative(
                id=creative_id,
                account_id=account_id,
                name=f"Criativo {creative_id}",
                thumbnail_url=None,
                primary_text=None,
                headline=None,
                call_to_action=None
            )
            self.db.add(creative)
        
        return creative
