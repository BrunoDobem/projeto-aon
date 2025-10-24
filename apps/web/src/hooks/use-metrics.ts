import { useQuery } from '@tanstack/react-query'
import { apiClient } from '@/lib/api'
import { MetricsFilters, TableFilters, TimeSeriesResponse, OverviewResponse, PaginatedResponse } from '@/types'

export function useOverview(filters: MetricsFilters) {
  return useQuery({
    queryKey: ['overview', filters],
    queryFn: () => apiClient.getOverview(filters),
    enabled: !!filters.account_id && !!filters.from && !!filters.to,
  })
}

export function useTimeSeries(filters: MetricsFilters, metrics: string[]) {
  return useQuery({
    queryKey: ['timeSeries', filters, metrics],
    queryFn: () => apiClient.getTimeSeries(filters, metrics),
    enabled: !!filters.account_id && !!filters.from && !!filters.to && metrics.length > 0,
  })
}

export function useMetricsTable(filters: TableFilters) {
  return useQuery({
    queryKey: ['metricsTable', filters],
    queryFn: () => apiClient.getMetricsTable(filters),
    enabled: !!filters.account_id && !!filters.from && !!filters.to,
  })
}

export function useAccounts() {
  return useQuery({
    queryKey: ['accounts'],
    queryFn: () => apiClient.getAccounts(),
  })
}

export function useCampaigns(accountId: string) {
  return useQuery({
    queryKey: ['campaigns', accountId],
    queryFn: () => apiClient.getCampaigns(accountId),
    enabled: !!accountId,
  })
}

export function useAdSets(campaignId: string) {
  return useQuery({
    queryKey: ['adSets', campaignId],
    queryFn: () => apiClient.getAdSets(campaignId),
    enabled: !!campaignId,
  })
}

export function useAds(adSetId: string) {
  return useQuery({
    queryKey: ['ads', adSetId],
    queryFn: () => apiClient.getAds(adSetId),
    enabled: !!adSetId,
  })
}

export function useCreatives(accountId: string) {
  return useQuery({
    queryKey: ['creatives', accountId],
    queryFn: () => apiClient.getCreatives(accountId),
    enabled: !!accountId,
  })
}

export function useTargets(accountId?: string) {
  return useQuery({
    queryKey: ['targets', accountId],
    queryFn: () => apiClient.getTargets(accountId),
  })
}
