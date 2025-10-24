"""Initial migration

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create tenants table
    op.create_table('tenants',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('slug', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_tenants_id'), 'tenants', ['id'], unique=False)
    op.create_index(op.f('ix_tenants_slug'), 'tenants', ['slug'], unique=True)

    # Create users table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=True),
        sa.Column('role', sa.Enum('admin', 'analyst', 'viewer', name='userrole'), nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)

    # Create api_credentials table
    op.create_table('api_credentials',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('provider', sa.Enum('META', 'CRM', 'OTHER', name='providertype'), nullable=False),
        sa.Column('client_id', sa.String(length=255), nullable=True),
        sa.Column('client_secret', sa.Text(), nullable=True),
        sa.Column('access_token_enc', sa.Text(), nullable=True),
        sa.Column('refresh_token_enc', sa.Text(), nullable=True),
        sa.Column('expires_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_api_credentials_id'), 'api_credentials', ['id'], unique=False)

    # Create ad_accounts table
    op.create_table('ad_accounts',
        sa.Column('id', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('business_id', sa.String(length=50), nullable=True),
        sa.Column('currency', sa.String(length=3), nullable=False),
        sa.Column('timezone', sa.String(length=50), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_ad_accounts_id'), 'ad_accounts', ['id'], unique=False)

    # Create campaigns table
    op.create_table('campaigns',
        sa.Column('id', sa.String(length=50), nullable=False),
        sa.Column('account_id', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('objective', sa.Enum('AWARENESS', 'TRAFFIC', 'ENGAGEMENT', 'APP_INSTALLS', 'VIDEO_VIEWS', 'LEAD_GENERATION', 'MESSAGES', 'CONVERSIONS', 'CATALOG_SALES', 'STORE_TRAFFIC', name='campaignobjective'), nullable=False),
        sa.Column('status', sa.Enum('ACTIVE', 'PAUSED', 'DELETED', 'ARCHIVED', name='campaignstatus'), nullable=False),
        sa.Column('created_time', sa.DateTime(), nullable=False),
        sa.Column('updated_time', sa.DateTime(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['account_id'], ['ad_accounts.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_campaigns_id'), 'campaigns', ['id'], unique=False)

    # Create ad_sets table
    op.create_table('ad_sets',
        sa.Column('id', sa.String(length=50), nullable=False),
        sa.Column('campaign_id', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('optimization_goal', sa.String(length=100), nullable=True),
        sa.Column('billing_event', sa.String(length=50), nullable=True),
        sa.Column('daily_budget', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('start_time', sa.DateTime(), nullable=True),
        sa.Column('end_time', sa.DateTime(), nullable=True),
        sa.Column('status', sa.Enum('ACTIVE', 'PAUSED', 'DELETED', 'ARCHIVED', name='adsetstatus'), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['campaign_id'], ['campaigns.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_ad_sets_id'), 'ad_sets', ['id'], unique=False)

    # Create ads table
    op.create_table('ads',
        sa.Column('id', sa.String(length=50), nullable=False),
        sa.Column('ad_set_id', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('creative_id', sa.String(length=50), nullable=True),
        sa.Column('status', sa.Enum('ACTIVE', 'PAUSED', 'DELETED', 'ARCHIVED', name='adstatus'), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['ad_set_id'], ['ad_sets.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_ads_id'), 'ads', ['id'], unique=False)

    # Create creatives table
    op.create_table('creatives',
        sa.Column('id', sa.String(length=50), nullable=False),
        sa.Column('account_id', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('thumbnail_url', sa.Text(), nullable=True),
        sa.Column('primary_text', sa.Text(), nullable=True),
        sa.Column('headline', sa.String(length=255), nullable=True),
        sa.Column('call_to_action', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['account_id'], ['ad_accounts.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_creatives_id'), 'creatives', ['id'], unique=False)

    # Create metrics_daily table
    op.create_table('metrics_daily',
        sa.Column('id', sa.BigInteger(), nullable=False),
        sa.Column('date', sa.DateTime(), nullable=False),
        sa.Column('account_id', sa.String(length=50), nullable=False),
        sa.Column('campaign_id', sa.String(length=50), nullable=True),
        sa.Column('ad_set_id', sa.String(length=50), nullable=True),
        sa.Column('ad_id', sa.String(length=50), nullable=True),
        sa.Column('creative_id', sa.String(length=50), nullable=True),
        sa.Column('breakdown_age', sa.String(length=20), nullable=True),
        sa.Column('breakdown_gender', sa.String(length=10), nullable=True),
        sa.Column('breakdown_region', sa.String(length=100), nullable=True),
        sa.Column('breakdown_placement', sa.String(length=50), nullable=True),
        sa.Column('breakdown_device_platform', sa.String(length=50), nullable=True),
        sa.Column('impressions', sa.BigInteger(), nullable=True),
        sa.Column('clicks', sa.BigInteger(), nullable=True),
        sa.Column('spend', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('cpm', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column('cpc', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column('ctr', sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column('conversions', sa.BigInteger(), nullable=True),
        sa.Column('revenue', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('roas', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column('frequency', sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column('reach', sa.BigInteger(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['account_id'], ['ad_accounts.id'], ),
        sa.ForeignKeyConstraint(['ad_id'], ['ads.id'], ),
        sa.ForeignKeyConstraint(['ad_set_id'], ['ad_sets.id'], ),
        sa.ForeignKeyConstraint(['campaign_id'], ['campaigns.id'], ),
        sa.ForeignKeyConstraint(['creative_id'], ['creatives.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_metrics_daily_date'), 'metrics_daily', ['date'], unique=False)
    op.create_index(op.f('ix_metrics_daily_account_id'), 'metrics_daily', ['account_id'], unique=False)
    op.create_index(op.f('ix_metrics_daily_campaign_id'), 'metrics_daily', ['campaign_id'], unique=False)
    op.create_index(op.f('ix_metrics_daily_ad_set_id'), 'metrics_daily', ['ad_set_id'], unique=False)
    op.create_index(op.f('ix_metrics_daily_ad_id'), 'metrics_daily', ['ad_id'], unique=False)
    op.create_index(op.f('ix_metrics_daily_creative_id'), 'metrics_daily', ['creative_id'], unique=False)
    op.create_index(op.f('ix_metrics_daily_breakdown_age'), 'metrics_daily', ['breakdown_age'], unique=False)
    op.create_index(op.f('ix_metrics_daily_breakdown_gender'), 'metrics_daily', ['breakdown_gender'], unique=False)
    op.create_index(op.f('ix_metrics_daily_breakdown_region'), 'metrics_daily', ['breakdown_region'], unique=False)
    op.create_index(op.f('ix_metrics_daily_breakdown_placement'), 'metrics_daily', ['breakdown_placement'], unique=False)
    op.create_index(op.f('ix_metrics_daily_breakdown_device_platform'), 'metrics_daily', ['breakdown_device_platform'], unique=False)
    op.create_index('idx_metrics_daily_date_account', 'metrics_daily', ['date', 'account_id'], unique=False)
    op.create_index('idx_metrics_daily_campaign', 'metrics_daily', ['date', 'campaign_id'], unique=False)
    op.create_index('idx_metrics_daily_breakdowns', 'metrics_daily', ['date', 'breakdown_age', 'breakdown_gender', 'breakdown_region'], unique=False)

    # Create metrics_hourly table
    op.create_table('metrics_hourly',
        sa.Column('id', sa.BigInteger(), nullable=False),
        sa.Column('timestamp_hour', sa.DateTime(), nullable=False),
        sa.Column('account_id', sa.String(length=50), nullable=False),
        sa.Column('campaign_id', sa.String(length=50), nullable=True),
        sa.Column('ad_set_id', sa.String(length=50), nullable=True),
        sa.Column('ad_id', sa.String(length=50), nullable=True),
        sa.Column('creative_id', sa.String(length=50), nullable=True),
        sa.Column('breakdown_age', sa.String(length=20), nullable=True),
        sa.Column('breakdown_gender', sa.String(length=10), nullable=True),
        sa.Column('breakdown_region', sa.String(length=100), nullable=True),
        sa.Column('breakdown_placement', sa.String(length=50), nullable=True),
        sa.Column('breakdown_device_platform', sa.String(length=50), nullable=True),
        sa.Column('impressions', sa.BigInteger(), nullable=True),
        sa.Column('clicks', sa.BigInteger(), nullable=True),
        sa.Column('spend', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('cpm', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column('cpc', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column('ctr', sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column('conversions', sa.BigInteger(), nullable=True),
        sa.Column('revenue', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('roas', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column('frequency', sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column('reach', sa.BigInteger(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['account_id'], ['ad_accounts.id'], ),
        sa.ForeignKeyConstraint(['ad_id'], ['ads.id'], ),
        sa.ForeignKeyConstraint(['ad_set_id'], ['ad_sets.id'], ),
        sa.ForeignKeyConstraint(['campaign_id'], ['campaigns.id'], ),
        sa.ForeignKeyConstraint(['creative_id'], ['creatives.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_metrics_hourly_timestamp_hour'), 'metrics_hourly', ['timestamp_hour'], unique=False)
    op.create_index(op.f('ix_metrics_hourly_account_id'), 'metrics_hourly', ['account_id'], unique=False)
    op.create_index(op.f('ix_metrics_hourly_campaign_id'), 'metrics_hourly', ['campaign_id'], unique=False)
    op.create_index(op.f('ix_metrics_hourly_ad_set_id'), 'metrics_hourly', ['ad_set_id'], unique=False)
    op.create_index(op.f('ix_metrics_hourly_ad_id'), 'metrics_hourly', ['ad_id'], unique=False)
    op.create_index(op.f('ix_metrics_hourly_creative_id'), 'metrics_hourly', ['creative_id'], unique=False)
    op.create_index(op.f('ix_metrics_hourly_breakdown_age'), 'metrics_hourly', ['breakdown_age'], unique=False)
    op.create_index(op.f('ix_metrics_hourly_breakdown_gender'), 'metrics_hourly', ['breakdown_gender'], unique=False)
    op.create_index(op.f('ix_metrics_hourly_breakdown_region'), 'metrics_hourly', ['breakdown_region'], unique=False)
    op.create_index(op.f('ix_metrics_hourly_breakdown_placement'), 'metrics_hourly', ['breakdown_placement'], unique=False)
    op.create_index(op.f('ix_metrics_hourly_breakdown_device_platform'), 'metrics_hourly', ['breakdown_device_platform'], unique=False)
    op.create_index('idx_metrics_hourly_timestamp_account', 'metrics_hourly', ['timestamp_hour', 'account_id'], unique=False)
    op.create_index('idx_metrics_hourly_campaign', 'metrics_hourly', ['timestamp_hour', 'campaign_id'], unique=False)
    op.create_index('idx_metrics_hourly_breakdowns', 'metrics_hourly', ['timestamp_hour', 'breakdown_age', 'breakdown_gender', 'breakdown_region'], unique=False)

    # Create targets table
    op.create_table('targets',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('account_id', sa.String(length=50), nullable=True),
        sa.Column('campaign_id', sa.String(length=50), nullable=True),
        sa.Column('ad_set_id', sa.String(length=50), nullable=True),
        sa.Column('target_type', sa.Enum('CPA', 'ROAS', 'CTR', 'CPM', 'CPC', name='targettype'), nullable=False),
        sa.Column('target_value', sa.Numeric(precision=10, scale=4), nullable=False),
        sa.Column('effective_from', sa.DateTime(), nullable=False),
        sa.Column('effective_to', sa.DateTime(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['account_id'], ['ad_accounts.id'], ),
        sa.ForeignKeyConstraint(['ad_set_id'], ['ad_sets.id'], ),
        sa.ForeignKeyConstraint(['campaign_id'], ['campaigns.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_targets_id'), 'targets', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_targets_id'), table_name='targets')
    op.drop_table('targets')
    op.drop_index('idx_metrics_hourly_breakdowns', table_name='metrics_hourly')
    op.drop_index('idx_metrics_hourly_campaign', table_name='metrics_hourly')
    op.drop_index('idx_metrics_hourly_timestamp_account', table_name='metrics_hourly')
    op.drop_index(op.f('ix_metrics_hourly_breakdown_device_platform'), table_name='metrics_hourly')
    op.drop_index(op.f('ix_metrics_hourly_breakdown_placement'), table_name='metrics_hourly')
    op.drop_index(op.f('ix_metrics_hourly_breakdown_region'), table_name='metrics_hourly')
    op.drop_index(op.f('ix_metrics_hourly_breakdown_gender'), table_name='metrics_hourly')
    op.drop_index(op.f('ix_metrics_hourly_breakdown_age'), table_name='metrics_hourly')
    op.drop_index(op.f('ix_metrics_hourly_creative_id'), table_name='metrics_hourly')
    op.drop_index(op.f('ix_metrics_hourly_ad_id'), table_name='metrics_hourly')
    op.drop_index(op.f('ix_metrics_hourly_ad_set_id'), table_name='metrics_hourly')
    op.drop_index(op.f('ix_metrics_hourly_campaign_id'), table_name='metrics_hourly')
    op.drop_index(op.f('ix_metrics_hourly_account_id'), table_name='metrics_hourly')
    op.drop_index(op.f('ix_metrics_hourly_timestamp_hour'), table_name='metrics_hourly')
    op.drop_table('metrics_hourly')
    op.drop_index('idx_metrics_daily_breakdowns', table_name='metrics_daily')
    op.drop_index('idx_metrics_daily_campaign', table_name='metrics_daily')
    op.drop_index('idx_metrics_daily_date_account', table_name='metrics_daily')
    op.drop_index(op.f('ix_metrics_daily_breakdown_device_platform'), table_name='metrics_daily')
    op.drop_index(op.f('ix_metrics_daily_breakdown_placement'), table_name='metrics_daily')
    op.drop_index(op.f('ix_metrics_daily_breakdown_region'), table_name='metrics_daily')
    op.drop_index(op.f('ix_metrics_daily_breakdown_gender'), table_name='metrics_daily')
    op.drop_index(op.f('ix_metrics_daily_breakdown_age'), table_name='metrics_daily')
    op.drop_index(op.f('ix_metrics_daily_creative_id'), table_name='metrics_daily')
    op.drop_index(op.f('ix_metrics_daily_ad_id'), table_name='metrics_daily')
    op.drop_index(op.f('ix_metrics_daily_ad_set_id'), table_name='metrics_daily')
    op.drop_index(op.f('ix_metrics_daily_campaign_id'), table_name='metrics_daily')
    op.drop_index(op.f('ix_metrics_daily_account_id'), table_name='metrics_daily')
    op.drop_index(op.f('ix_metrics_daily_date'), table_name='metrics_daily')
    op.drop_table('metrics_daily')
    op.drop_index(op.f('ix_creatives_id'), table_name='creatives')
    op.drop_table('creatives')
    op.drop_index(op.f('ix_ads_id'), table_name='ads')
    op.drop_table('ads')
    op.drop_index(op.f('ix_ad_sets_id'), table_name='ad_sets')
    op.drop_table('ad_sets')
    op.drop_index(op.f('ix_campaigns_id'), table_name='campaigns')
    op.drop_table('campaigns')
    op.drop_index(op.f('ix_ad_accounts_id'), table_name='ad_accounts')
    op.drop_table('ad_accounts')
    op.drop_index(op.f('ix_api_credentials_id'), table_name='api_credentials')
    op.drop_table('api_credentials')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')
    op.drop_index(op.f('ix_tenants_slug'), table_name='tenants')
    op.drop_index(op.f('ix_tenants_id'), table_name='tenants')
    op.drop_table('tenants')
