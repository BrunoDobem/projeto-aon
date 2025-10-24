'use client'

import { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { DateRangePicker } from '@/components/date-range-picker'
import { GranularityToggle } from '@/components/granularity-toggle'
import { BreakdownMultiSelect } from '@/components/breakdown-multi-select'
import { KPICards } from '@/components/kpi-cards'
import { TimeSeriesChart } from '@/components/time-series-chart'
import { MetricsTable } from '@/components/metrics-table'
import { useOverview, useTimeSeries } from '@/hooks/use-metrics'
import { MetricsFilters } from '@/types'
import { getDateRangePresets } from '@/lib/utils'

export function Dashboard() {
  const [filters, setFilters] = useState<MetricsFilters>({
    account_id: 'act_123456789',
    from: getDateRangePresets().last30Days.from,
    to: getDateRangePresets().last30Days.to,
    granularity: 'daily',
    breakdowns: []
  })

  const [showComparison, setShowComparison] = useState(false)
  const [comparisonFilters, setComparisonFilters] = useState<Partial<MetricsFilters>>({})

  const { data: overview, isLoading: overviewLoading } = useOverview(filters)
  const { data: timeSeries, isLoading: timeSeriesLoading } = useTimeSeries(filters, [
    'impressions', 'clicks', 'spend', 'conversions', 'revenue'
  ])

  const handleFiltersChange = (newFilters: Partial<MetricsFilters>) => {
    setFilters(prev => ({ ...prev, ...newFilters }))
  }

  const handleComparisonToggle = () => {
    if (!showComparison) {
      // Calcular período de comparação (mesmo período anterior)
      const fromDate = new Date(filters.from)
      const toDate = new Date(filters.to)
      const periodDays = Math.ceil((toDate.getTime() - fromDate.getTime()) / (1000 * 60 * 60 * 24))
      
      const comparisonTo = new Date(fromDate)
      comparisonTo.setDate(comparisonTo.getDate() - 1)
      
      const comparisonFrom = new Date(comparisonTo)
      comparisonFrom.setDate(comparisonFrom.getDate() - periodDays)
      
      setComparisonFilters({
        from: comparisonFrom.toISOString().split('T')[0],
        to: comparisonTo.toISOString().split('T')[0]
      })
    }
    setShowComparison(!showComparison)
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Meta Ads Analytics</h1>
              <p className="text-gray-600">Análise de performance das suas campanhas</p>
            </div>
            <div className="flex space-x-4">
              <Button variant="outline" onClick={handleComparisonToggle}>
                {showComparison ? 'Ocultar' : 'Mostrar'} Comparação
              </Button>
              <Button>Sincronizar Dados</Button>
            </div>
          </div>
        </div>
      </div>

      {/* Filtros */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {/* Conta */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Conta
              </label>
              <Select
                value={filters.account_id}
                onValueChange={(value) => handleFiltersChange({ account_id: value })}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Selecionar conta" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="act_123456789">Conta Principal</SelectItem>
                  <SelectItem value="act_987654321">Conta Secundária</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* Período */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Período
              </label>
              <DateRangePicker
                from={filters.from}
                to={filters.to}
                onDateChange={(from, to) => handleFiltersChange({ from, to })}
              />
            </div>

            {/* Granularidade */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Granularidade
              </label>
              <GranularityToggle
                value={filters.granularity}
                onChange={(granularity) => handleFiltersChange({ granularity })}
              />
            </div>

            {/* Breakdowns */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Breakdowns
              </label>
              <BreakdownMultiSelect
                value={filters.breakdowns}
                onChange={(breakdowns) => handleFiltersChange({ breakdowns })}
              />
            </div>
          </div>

          {/* Comparação */}
          {showComparison && (
            <div className="mt-4 pt-4 border-t">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Período de Comparação
                  </label>
                  <DateRangePicker
                    from={comparisonFilters.from || ''}
                    to={comparisonFilters.to || ''}
                    onDateChange={(from, to) => setComparisonFilters({ from, to })}
                  />
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Conteúdo Principal */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* KPIs */}
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Visão Geral</h2>
          <KPICards 
            data={overview} 
            isLoading={overviewLoading}
            comparisonData={showComparison ? comparisonFilters : undefined}
          />
        </div>

        {/* Gráficos */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          <Card>
            <CardHeader>
              <CardTitle>Impressões e Cliques</CardTitle>
              <CardDescription>
                Evolução das impressões e cliques ao longo do tempo
              </CardDescription>
            </CardHeader>
            <CardContent>
              <TimeSeriesChart
                data={timeSeries}
                metrics={['impressions', 'clicks']}
                isLoading={timeSeriesLoading}
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Gastos e Receita</CardTitle>
              <CardDescription>
                Evolução dos gastos e receita ao longo do tempo
              </CardDescription>
            </CardHeader>
            <CardContent>
              <TimeSeriesChart
                data={timeSeries}
                metrics={['spend', 'revenue']}
                isLoading={timeSeriesLoading}
              />
            </CardContent>
          </Card>
        </div>

        {/* Tabela de Métricas */}
        <Card>
          <CardHeader>
            <CardTitle>Métricas Detalhadas</CardTitle>
            <CardDescription>
              Dados detalhados com possibilidade de filtros e ordenação
            </CardDescription>
          </CardHeader>
          <CardContent>
            <MetricsTable filters={filters} />
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
