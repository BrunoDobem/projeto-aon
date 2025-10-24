"""
Cliente para Meta Marketing API
"""
import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

import httpx
from faker import Faker

from app.config import settings

logger = logging.getLogger(__name__)
fake = Faker()


class MetaAdsClient:
    """Cliente para interagir com a Meta Marketing API"""
    
    def __init__(self, access_token: Optional[str] = None):
        self.access_token = access_token
        self.base_url = "https://graph.facebook.com/v18.0"
        self.is_mock_mode = not bool(access_token and settings.meta_app_id)
        
        if self.is_mock_mode:
            logger.info("Executando em modo mock - credenciais da Meta não configuradas")
    
    async def get_accounts(self) -> List[Dict[str, Any]]:
        """Obter lista de contas de anúncios"""
        if self.is_mock_mode:
            return self._generate_mock_accounts()
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/me/adaccounts",
                    params={
                        "access_token": self.access_token,
                        "fields": "id,name,account_status,currency,timezone_name,business"
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data.get("data", [])
        except Exception as e:
            logger.error(f"Erro ao obter contas: {e}")
            return []
    
    async def get_campaigns(self, account_id: str) -> List[Dict[str, Any]]:
        """Obter campanhas de uma conta"""
        if self.is_mock_mode:
            return self._generate_mock_campaigns(account_id)
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/{account_id}/campaigns",
                    params={
                        "access_token": self.access_token,
                        "fields": "id,name,objective,status,created_time,updated_time"
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data.get("data", [])
        except Exception as e:
            logger.error(f"Erro ao obter campanhas: {e}")
            return []
    
    async def get_ad_sets(self, campaign_id: str) -> List[Dict[str, Any]]:
        """Obter conjuntos de anúncios de uma campanha"""
        if self.is_mock_mode:
            return self._generate_mock_ad_sets(campaign_id)
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/{campaign_id}/adsets",
                    params={
                        "access_token": self.access_token,
                        "fields": "id,name,optimization_goal,billing_event,daily_budget,start_time,end_time,status"
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data.get("data", [])
        except Exception as e:
            logger.error(f"Erro ao obter conjuntos de anúncios: {e}")
            return []
    
    async def get_ads(self, ad_set_id: str) -> List[Dict[str, Any]]:
        """Obter anúncios de um conjunto"""
        if self.is_mock_mode:
            return self._generate_mock_ads(ad_set_id)
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/{ad_set_id}/ads",
                    params={
                        "access_token": self.access_token,
                        "fields": "id,name,creative{id},status"
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data.get("data", [])
        except Exception as e:
            logger.error(f"Erro ao obter anúncios: {e}")
            return []
    
    async def get_insights(
        self,
        object_id: str,
        level: str,
        start_date: datetime,
        end_date: datetime,
        breakdowns: Optional[List[str]] = None,
        time_increment: int = 1
    ) -> List[Dict[str, Any]]:
        """Obter insights de uma campanha, conjunto ou anúncio"""
        if self.is_mock_mode:
            return self._generate_mock_insights(
                object_id, level, start_date, end_date, breakdowns, time_increment
            )
        
        try:
            params = {
                "access_token": self.access_token,
                "level": level,
                "time_range": json.dumps({
                    "since": start_date.strftime("%Y-%m-%d"),
                    "until": end_date.strftime("%Y-%m-%d")
                }),
                "time_increment": time_increment,
                "fields": "impressions,clicks,spend,cpm,cpc,ctr,conversions,revenue,roas,frequency,reach"
            }
            
            if breakdowns:
                params["breakdowns"] = ",".join(breakdowns)
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/{object_id}/insights",
                    params=params
                )
                response.raise_for_status()
                data = response.json()
                return data.get("data", [])
        except Exception as e:
            logger.error(f"Erro ao obter insights: {e}")
            return []
    
    def _generate_mock_accounts(self) -> List[Dict[str, Any]]:
        """Gerar dados mock para contas"""
        return [
            {
                "id": "act_123456789",
                "name": "Minha Conta de Anúncios",
                "account_status": 1,
                "currency": "BRL",
                "timezone_name": "America/Sao_Paulo",
                "business": {"id": "123456789"}
            },
            {
                "id": "act_987654321",
                "name": "Conta Secundária",
                "account_status": 1,
                "currency": "USD",
                "timezone_name": "America/New_York",
                "business": {"id": "987654321"}
            }
        ]
    
    def _generate_mock_campaigns(self, account_id: str) -> List[Dict[str, Any]]:
        """Gerar dados mock para campanhas"""
        return [
            {
                "id": f"camp_{fake.random_int(min=100000, max=999999)}",
                "name": "Campanha de Conversão",
                "objective": "CONVERSIONS",
                "status": "ACTIVE",
                "created_time": (datetime.now() - timedelta(days=30)).isoformat(),
                "updated_time": datetime.now().isoformat()
            },
            {
                "id": f"camp_{fake.random_int(min=100000, max=999999)}",
                "name": "Campanha de Tráfego",
                "objective": "TRAFFIC",
                "status": "ACTIVE",
                "created_time": (datetime.now() - timedelta(days=15)).isoformat(),
                "updated_time": datetime.now().isoformat()
            }
        ]
    
    def _generate_mock_ad_sets(self, campaign_id: str) -> List[Dict[str, Any]]:
        """Gerar dados mock para conjuntos de anúncios"""
        return [
            {
                "id": f"adset_{fake.random_int(min=100000, max=999999)}",
                "name": "Conjunto 18-65",
                "optimization_goal": "CONVERSIONS",
                "billing_event": "IMPRESSIONS",
                "daily_budget": "100.00",
                "start_time": (datetime.now() - timedelta(days=30)).isoformat(),
                "end_time": None,
                "status": "ACTIVE"
            }
        ]
    
    def _generate_mock_ads(self, ad_set_id: str) -> List[Dict[str, Any]]:
        """Gerar dados mock para anúncios"""
        return [
            {
                "id": f"ad_{fake.random_int(min=100000, max=999999)}",
                "name": "Anúncio Principal",
                "creative": {"id": f"creative_{fake.random_int(min=100000, max=999999)}"},
                "status": "ACTIVE"
            }
        ]
    
    def _generate_mock_insights(
        self,
        object_id: str,
        level: str,
        start_date: datetime,
        end_date: datetime,
        breakdowns: Optional[List[str]] = None,
        time_increment: int = 1
    ) -> List[Dict[str, Any]]:
        """Gerar dados mock para insights"""
        insights = []
        current_date = start_date
        
        while current_date <= end_date:
            base_insight = {
                "date_start": current_date.strftime("%Y-%m-%d"),
                "date_stop": current_date.strftime("%Y-%m-%d"),
                "impressions": fake.random_int(min=1000, max=50000),
                "clicks": fake.random_int(min=50, max=2000),
                "spend": round(fake.random.uniform(10.0, 500.0), 2),
                "cpm": round(fake.random.uniform(1.0, 10.0), 4),
                "cpc": round(fake.random.uniform(0.5, 5.0), 4),
                "ctr": round(fake.random.uniform(0.01, 0.05), 4),
                "conversions": fake.random_int(min=0, max=100),
                "revenue": round(fake.random.uniform(0, 1000.0), 2),
                "roas": round(fake.random.uniform(0.5, 5.0), 4),
                "frequency": round(fake.random.uniform(1.0, 3.0), 2),
                "reach": fake.random_int(min=500, max=25000)
            }
            
            # Adicionar breakdowns se especificados
            if breakdowns:
                for breakdown in breakdowns:
                    if breakdown == "age":
                        base_insight["age"] = fake.random_element(["18-24", "25-34", "35-44", "45-54", "55-64", "65+"])
                    elif breakdown == "gender":
                        base_insight["gender"] = fake.random_element(["male", "female"])
                    elif breakdown == "region":
                        base_insight["region"] = fake.random_element(["São Paulo", "Rio de Janeiro", "Minas Gerais", "Bahia"])
                    elif breakdown == "publisher_platform":
                        base_insight["publisher_platform"] = fake.random_element(["facebook", "instagram", "messenger"])
                    elif breakdown == "device_platform":
                        base_insight["device_platform"] = fake.random_element(["mobile", "desktop"])
            
            insights.append(base_insight)
            
            if time_increment == 1:
                current_date += timedelta(days=1)
            else:
                current_date += timedelta(hours=1)
        
        return insights
