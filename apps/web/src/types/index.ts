// Tipos compartilhados entre frontend e backend

export interface DateRange {
  from: string
  to: string
}

export interface KPICard {
  metric: string
  value: number
  previous_value?: number
  change_percent?: number
  change_absolute?: number
}

export interface OverviewResponse {
  kpis: KPICard[]
  period: DateRange
  comparison_period?: DateRange
}

export interface MetricsFilters {
  account_id: string
  from: string
  to: string
  granularity: 'daily' | 'hourly'
  compare_from?: string
  compare_to?: string
  breakdowns: string[]
  campaign_id?: string
  ad_set_id?: string
  ad_id?: string
  creative_id?: string
  attribution_window?: number
}

export interface TableFilters extends MetricsFilters {
  page: number
  page_size: number
  sort_by?: string
  sort_order: 'asc' | 'desc'
}

export interface TimeSeriesData {
  timestamp: string
  value: number
  breakdowns: Record<string, string>
}

export interface TimeSeriesResponse {
  metric: string
  data: TimeSeriesData[]
}

export interface AdAccount {
  id: string
  name: string
  business_id?: string
  currency: string
  timezone: string
  is_active: boolean
  created_at: string
}

export interface Campaign {
  id: string
  account_id: string
  name: string
  objective: string
  status: string
  created_time: string
  updated_time: string
}

export interface AdSet {
  id: string
  campaign_id: string
  name: string
  optimization_goal?: string
  billing_event?: string
  daily_budget?: number
  start_time?: string
  end_time?: string
  status: string
}

export interface Ad {
  id: string
  ad_set_id: string
  name: string
  creative_id?: string
  status: string
}

export interface Creative {
  id: string
  account_id: string
  name: string
  thumbnail_url?: string
  primary_text?: string
  headline?: string
  call_to_action?: string
}

export interface Target {
  id: number
  account_id?: string
  campaign_id?: string
  ad_set_id?: string
  target_type: string
  target_value: number
  effective_from: string
  effective_to?: string
  is_active: boolean
  created_at: string
}

export interface PaginatedResponse<T> {
  data: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface HealthResponse {
  status: string
  timestamp: string
  version: string
  dependencies: Record<string, string>
}

// Enums
export enum Granularity {
  DAILY = 'daily',
  HOURLY = 'hourly'
}

export enum BreakdownType {
  AGE = 'age',
  GENDER = 'gender',
  REGION = 'region',
  PLACEMENT = 'placement',
  DEVICE = 'device'
}

export enum TargetType {
  CPA = 'CPA',
  ROAS = 'ROAS',
  CTR = 'CTR',
  CPM = 'CPM',
  CPC = 'CPC'
}

export enum CampaignObjective {
  AWARENESS = 'AWARENESS',
  TRAFFIC = 'TRAFFIC',
  ENGAGEMENT = 'ENGAGEMENT',
  APP_INSTALLS = 'APP_INSTALLS',
  VIDEO_VIEWS = 'VIDEO_VIEWS',
  LEAD_GENERATION = 'LEAD_GENERATION',
  MESSAGES = 'MESSAGES',
  CONVERSIONS = 'CONVERSIONS',
  CATALOG_SALES = 'CATALOG_SALES',
  STORE_TRAFFIC = 'STORE_TRAFFIC'
}

export enum CampaignStatus {
  ACTIVE = 'ACTIVE',
  PAUSED = 'PAUSED',
  DELETED = 'DELETED',
  ARCHIVED = 'ARCHIVED'
}
