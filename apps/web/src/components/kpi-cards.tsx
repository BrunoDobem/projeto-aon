'use client'

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { OverviewResponse, KPICard } from '@/types'
import { formatCurrency, formatNumber, formatPercentage, getChangeColor, getChangeIcon } from '@/lib/utils'
import { TrendingUp, TrendingDown, Minus } from 'lucide-react'

interface KPICardsProps {
  data?: OverviewResponse
  isLoading: boolean
  comparisonData?: any
}

export function KPICards({ data, isLoading, comparisonData }: KPICardsProps) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {Array.from({ length: 8 }).map((_, i) => (
          <Card key={i} className="animate-pulse">
            <CardHeader className="pb-2">
              <div className="h-4 bg-gray-200 rounded w-3/4"></div>
            </CardHeader>
            <CardContent>
              <div className="h-8 bg-gray-200 rounded w-1/2 mb-2"></div>
              <div className="h-3 bg-gray-200 rounded w-1/4"></div>
            </CardContent>
          </Card>
        ))}
      </div>
    )
  }

  if (!data) {
    return (
      <div className="text-center py-8">
        <p className="text-gray-500">Nenhum dado disponível</p>
      </div>
    )
  }

  const formatValue = (metric: string, value: number) => {
    switch (metric) {
      case 'Spend':
      case 'Revenue':
        return formatCurrency(value)
      case 'CTR':
      case 'CPC':
      case 'CPM':
      case 'ROAS':
        return formatPercentage(value * 100, 2)
      case 'CPA':
        return formatCurrency(value)
      default:
        return formatNumber(value)
    }
  }

  const getMetricIcon = (metric: string) => {
    switch (metric) {
      case 'Impressions':
        return '👁️'
      case 'Clicks':
        return '🖱️'
      case 'Spend':
        return '💰'
      case 'Conversions':
        return '🎯'
      case 'Revenue':
        return '💵'
      case 'CTR':
        return '📊'
      case 'CPC':
        return '💸'
      case 'CPM':
        return '📈'
      case 'ROAS':
        return '🔄'
      case 'CPA':
        return '🎯'
      default:
        return '📊'
    }
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {data.kpis.map((kpi) => (
        <Card key={kpi.metric} className="hover:shadow-md transition-shadow">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-gray-600">
              {kpi.metric}
            </CardTitle>
            <span className="text-2xl">{getMetricIcon(kpi.metric)}</span>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-gray-900 mb-1">
              {formatValue(kpi.metric, Number(kpi.value))}
            </div>
            
            {kpi.change_percent !== undefined && kpi.change_absolute !== undefined && (
              <div className="flex items-center text-sm">
                <span className={`flex items-center ${getChangeColor(Number(kpi.change_percent))}`}>
                  {getChangeIcon(Number(kpi.change_percent))}
                  <span className="ml-1">
                    {formatPercentage(Math.abs(Number(kpi.change_percent)), 1)}
                  </span>
                </span>
                <span className="text-gray-500 ml-2">
                  vs período anterior
                </span>
              </div>
            )}
            
            {kpi.previous_value !== undefined && (
              <div className="text-xs text-gray-500 mt-1">
                Anterior: {formatValue(kpi.metric, Number(kpi.previous_value))}
              </div>
            )}
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
