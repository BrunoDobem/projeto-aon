"""
Modelos de dados para o sistema de analytics de Meta Ads
"""
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class UserRole(str, Enum):
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


class CampaignObjective(str, Enum):
    AWARENESS = "AWARENESS"
    TRAFFIC = "TRAFFIC"
    ENGAGEMENT = "ENGAGEMENT"
    APP_INSTALLS = "APP_INSTALLS"
    VIDEO_VIEWS = "VIDEO_VIEWS"
    LEAD_GENERATION = "LEAD_GENERATION"
    MESSAGES = "MESSAGES"
    CONVERSIONS = "CONVERSIONS"
    CATALOG_SALES = "CATALOG_SALES"
    STORE_TRAFFIC = "STORE_TRAFFIC"


class CampaignStatus(str, Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    DELETED = "DELETED"
    ARCHIVED = "ARCHIVED"


class AdSetStatus(str, Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    DELETED = "DELETED"
    ARCHIVED = "ARCHIVED"


class AdStatus(str, Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    DELETED = "DELETED"
    ARCHIVED = "ARCHIVED"


class TargetType(str, Enum):
    CPA = "CPA"
    ROAS = "ROAS"
    CTR = "CTR"
    CPM = "CPM"
    CPC = "CPC"


class ProviderType(str, Enum):
    META = "META"
    CRM = "CRM"
    OTHER = "OTHER"


class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    users = relationship("User", back_populates="tenant")
    api_credentials = relationship("ApiCredential", back_populates="tenant")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=True)
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.VIEWER)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

    # Relacionamentos
    tenant = relationship("Tenant", back_populates="users")


class ApiCredential(Base):
    __tablename__ = "api_credentials"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    provider = Column(SQLEnum(ProviderType), nullable=False)
    client_id = Column(String(255), nullable=True)
    client_secret = Column(Text, nullable=True)  # Criptografado
    access_token_enc = Column(Text, nullable=True)  # Criptografado
    refresh_token_enc = Column(Text, nullable=True)  # Criptografado
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relacionamentos
    tenant = relationship("Tenant", back_populates="api_credentials")


class AdAccount(Base):
    __tablename__ = "ad_accounts"

    id = Column(String(50), primary_key=True)  # Meta Account ID
    name = Column(String(255), nullable=False)
    business_id = Column(String(50), nullable=True)
    currency = Column(String(3), nullable=False, default="USD")
    timezone = Column(String(50), nullable=False, default="UTC")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    campaigns = relationship("Campaign", back_populates="account")
    creatives = relationship("Creative", back_populates="account")


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(String(50), primary_key=True)  # Meta Campaign ID
    account_id = Column(String(50), ForeignKey("ad_accounts.id"), nullable=False)
    name = Column(String(255), nullable=False)
    objective = Column(SQLEnum(CampaignObjective), nullable=False)
    status = Column(SQLEnum(CampaignStatus), nullable=False)
    created_time = Column(DateTime, nullable=False)
    updated_time = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    account = relationship("AdAccount", back_populates="campaigns")
    ad_sets = relationship("AdSet", back_populates="campaign")


class AdSet(Base):
    __tablename__ = "ad_sets"

    id = Column(String(50), primary_key=True)  # Meta AdSet ID
    campaign_id = Column(String(50), ForeignKey("campaigns.id"), nullable=False)
    name = Column(String(255), nullable=False)
    optimization_goal = Column(String(100), nullable=True)
    billing_event = Column(String(50), nullable=True)
    daily_budget = Column(Numeric(10, 2), nullable=True)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    status = Column(SQLEnum(AdSetStatus), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    campaign = relationship("Campaign", back_populates="ad_sets")
    ads = relationship("Ad", back_populates="ad_set")


class Ad(Base):
    __tablename__ = "ads"

    id = Column(String(50), primary_key=True)  # Meta Ad ID
    ad_set_id = Column(String(50), ForeignKey("ad_sets.id"), nullable=False)
    name = Column(String(255), nullable=False)
    creative_id = Column(String(50), nullable=True)
    status = Column(SQLEnum(AdStatus), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    ad_set = relationship("AdSet", back_populates="ads")


class Creative(Base):
    __tablename__ = "creatives"

    id = Column(String(50), primary_key=True)  # Meta Creative ID
    account_id = Column(String(50), ForeignKey("ad_accounts.id"), nullable=False)
    name = Column(String(255), nullable=False)
    thumbnail_url = Column(Text, nullable=True)
    primary_text = Column(Text, nullable=True)
    headline = Column(String(255), nullable=True)
    call_to_action = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    account = relationship("AdAccount", back_populates="creatives")


class MetricsDaily(Base):
    __tablename__ = "metrics_daily"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    date = Column(DateTime, nullable=False, index=True)
    account_id = Column(String(50), ForeignKey("ad_accounts.id"), nullable=False, index=True)
    campaign_id = Column(String(50), ForeignKey("campaigns.id"), nullable=True, index=True)
    ad_set_id = Column(String(50), ForeignKey("ad_sets.id"), nullable=True, index=True)
    ad_id = Column(String(50), ForeignKey("ads.id"), nullable=True, index=True)
    creative_id = Column(String(50), ForeignKey("creatives.id"), nullable=True, index=True)
    
    # Breakdowns
    breakdown_age = Column(String(20), nullable=True, index=True)
    breakdown_gender = Column(String(10), nullable=True, index=True)
    breakdown_region = Column(String(100), nullable=True, index=True)
    breakdown_placement = Column(String(50), nullable=True, index=True)
    breakdown_device_platform = Column(String(50), nullable=True, index=True)
    
    # Métricas
    impressions = Column(BigInteger, default=0)
    clicks = Column(BigInteger, default=0)
    spend = Column(Numeric(10, 2), default=0)
    cpm = Column(Numeric(10, 4), default=0)
    cpc = Column(Numeric(10, 4), default=0)
    ctr = Column(Numeric(5, 4), default=0)
    conversions = Column(BigInteger, default=0)
    revenue = Column(Numeric(10, 2), default=0)
    roas = Column(Numeric(10, 4), default=0)
    frequency = Column(Numeric(5, 2), default=0)
    reach = Column(BigInteger, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Índices compostos para performance
    __table_args__ = (
        Index("idx_metrics_daily_date_account", "date", "account_id"),
        Index("idx_metrics_daily_campaign", "date", "campaign_id"),
        Index("idx_metrics_daily_breakdowns", "date", "breakdown_age", "breakdown_gender", "breakdown_region"),
        UniqueConstraint("date", "account_id", "campaign_id", "ad_set_id", "ad_id", "creative_id", 
                        "breakdown_age", "breakdown_gender", "breakdown_region", "breakdown_placement", 
                        "breakdown_device_platform", name="unique_metrics_daily"),
    )


class MetricsHourly(Base):
    __tablename__ = "metrics_hourly"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    timestamp_hour = Column(DateTime, nullable=False, index=True)
    account_id = Column(String(50), ForeignKey("ad_accounts.id"), nullable=False, index=True)
    campaign_id = Column(String(50), ForeignKey("campaigns.id"), nullable=True, index=True)
    ad_set_id = Column(String(50), ForeignKey("ad_sets.id"), nullable=True, index=True)
    ad_id = Column(String(50), ForeignKey("ads.id"), nullable=True, index=True)
    creative_id = Column(String(50), ForeignKey("creatives.id"), nullable=True, index=True)
    
    # Breakdowns
    breakdown_age = Column(String(20), nullable=True, index=True)
    breakdown_gender = Column(String(10), nullable=True, index=True)
    breakdown_region = Column(String(100), nullable=True, index=True)
    breakdown_placement = Column(String(50), nullable=True, index=True)
    breakdown_device_platform = Column(String(50), nullable=True, index=True)
    
    # Métricas
    impressions = Column(BigInteger, default=0)
    clicks = Column(BigInteger, default=0)
    spend = Column(Numeric(10, 2), default=0)
    cpm = Column(Numeric(10, 4), default=0)
    cpc = Column(Numeric(10, 4), default=0)
    ctr = Column(Numeric(5, 4), default=0)
    conversions = Column(BigInteger, default=0)
    revenue = Column(Numeric(10, 2), default=0)
    roas = Column(Numeric(10, 4), default=0)
    frequency = Column(Numeric(5, 2), default=0)
    reach = Column(BigInteger, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Índices compostos para performance
    __table_args__ = (
        Index("idx_metrics_hourly_timestamp_account", "timestamp_hour", "account_id"),
        Index("idx_metrics_hourly_campaign", "timestamp_hour", "campaign_id"),
        Index("idx_metrics_hourly_breakdowns", "timestamp_hour", "breakdown_age", "breakdown_gender", "breakdown_region"),
        UniqueConstraint("timestamp_hour", "account_id", "campaign_id", "ad_set_id", "ad_id", "creative_id", 
                        "breakdown_age", "breakdown_gender", "breakdown_region", "breakdown_placement", 
                        "breakdown_device_platform", name="unique_metrics_hourly"),
    )


class Target(Base):
    __tablename__ = "targets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(String(50), ForeignKey("ad_accounts.id"), nullable=True)
    campaign_id = Column(String(50), ForeignKey("campaigns.id"), nullable=True)
    ad_set_id = Column(String(50), ForeignKey("ad_sets.id"), nullable=True)
    target_type = Column(SQLEnum(TargetType), nullable=False)
    target_value = Column(Numeric(10, 4), nullable=False)
    effective_from = Column(DateTime, nullable=False)
    effective_to = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relacionamentos
    account = relationship("AdAccount")
    campaign = relationship("Campaign")
    ad_set = relationship("AdSet")
