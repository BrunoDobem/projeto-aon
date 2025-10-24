'use client'

import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { MetricsFilters, PaginatedResponse } from '@/types'
import { formatCurrency, formatNumber, formatPercentage, formatDate } from '@/lib/utils'
import { ChevronLeft, ChevronRight, Download, Filter } from 'lucide-react'
import { useMetricsTable } from '@/hooks/use-metrics'

interface MetricsTableProps {
  filters: MetricsFilters
}

export function MetricsTable({ filters }: MetricsTableProps) {
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(50)
  const [sortBy, setSortBy] = useState<string>('date')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc')

  const tableFilters = {
    ...filters,
    page,
    page_size: pageSize,
    sort_by: sortBy,
    sort_order: sortOrder
  }

  const { data, isLoading, error } = useMetricsTable(tableFilters)

  const handleSort = (column: string) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')
    } else {
      setSortBy(column)
      setSortOrder('desc')
    }
  }

  const handleExport = () => {
    // TODO: Implementar exportação CSV
    console.log('Exportar dados')
  }

  if (isLoading) {
    return (
      <div className="space-y-4">
        <div className="flex justify-between items-center">
          <div className="h-8 bg-gray-200 rounded w-48 animate-pulse"></div>
          <div className="h-8 bg-gray-200 rounded w-32 animate-pulse"></div>
        </div>
        <div className="space-y-2">
          {Array.from({ length: 10 }).map((_, i) => (
            <div key={i} className="h-12 bg-gray-200 rounded animate-pulse"></div>
          ))}
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="text-center py-8">
        <p className="text-red-500">Erro ao carregar dados: {error.message}</p>
      </div>
    )
  }

  if (!data || data.data.length === 0) {
    return (
      <div className="text-center py-8">
        <p className="text-gray-500">Nenhum dado disponível</p>
      </div>
    )
  }

  const columns = [
    { key: 'date', label: 'Data', sortable: true },
    { key: 'campaign_id', label: 'Campanha', sortable: true },
    { key: 'ad_set_id', label: 'Conjunto', sortable: true },
    { key: 'ad_id', label: 'Anúncio', sortable: true },
    { key: 'impressions', label: 'Impressões', sortable: true },
    { key: 'clicks', label: 'Cliques', sortable: true },
    { key: 'spend', label: 'Gasto', sortable: true },
    { key: 'ctr', label: 'CTR', sortable: true },
    { key: 'cpc', label: 'CPC', sortable: true },
    { key: 'cpm', label: 'CPM', sortable: true },
    { key: 'conversions', label: 'Conversões', sortable: true },
    { key: 'revenue', label: 'Receita', sortable: true },
    { key: 'roas', label: 'ROAS', sortable: true }
  ]

  const formatValue = (key: string, value: any) => {
    if (value === null || value === undefined) return '-'
    
    switch (key) {
      case 'date':
        return formatDate(value)
      case 'spend':
      case 'revenue':
        return formatCurrency(Number(value))
      case 'ctr':
      case 'cpc':
      case 'cpm':
      case 'roas':
        return formatPercentage(Number(value) * 100, 2)
      case 'impressions':
      case 'clicks':
      case 'conversions':
        return formatNumber(Number(value))
      default:
        return value
    }
  }

  return (
    <div className="space-y-4">
      {/* Controles */}
      <div className="flex justify-between items-center">
        <div className="flex items-center space-x-4">
          <Select value={pageSize.toString()} onValueChange={(value) => setPageSize(Number(value))}>
            <SelectTrigger className="w-32">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="25">25 por página</SelectItem>
              <SelectItem value="50">50 por página</SelectItem>
              <SelectItem value="100">100 por página</SelectItem>
            </SelectContent>
          </Select>
          
          <span className="text-sm text-gray-500">
            {data.total} registros encontrados
          </span>
        </div>

        <div className="flex items-center space-x-2">
          <Button variant="outline" size="sm" onClick={handleExport}>
            <Download className="w-4 h-4 mr-2" />
            Exportar CSV
          </Button>
        </div>
      </div>

      {/* Tabela */}
      <div className="overflow-x-auto">
        <table className="w-full border-collapse">
          <thead>
            <tr className="border-b">
              {columns.map((column) => (
                <th
                  key={column.key}
                  className={`text-left py-3 px-4 font-medium text-gray-700 ${
                    column.sortable ? 'cursor-pointer hover:bg-gray-50' : ''
                  }`}
                  onClick={() => column.sortable && handleSort(column.key)}
                >
                  <div className="flex items-center">
                    {column.label}
                    {column.sortable && (
                      <span className="ml-1">
                        {sortBy === column.key ? (
                          sortOrder === 'asc' ? '↑' : '↓'
                        ) : (
                          '↕'
                        )}
                      </span>
                    )}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.data.map((row, index) => (
              <tr key={index} className="border-b hover:bg-gray-50">
                {columns.map((column) => (
                  <td key={column.key} className="py-3 px-4 text-sm">
                    {formatValue(column.key, row[column.key])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Paginação */}
      <div className="flex justify-between items-center">
        <div className="text-sm text-gray-500">
          Página {data.page} de {data.total_pages}
        </div>
        
        <div className="flex items-center space-x-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setPage(page - 1)}
            disabled={page === 1}
          >
            <ChevronLeft className="w-4 h-4" />
            Anterior
          </Button>
          
          <Button
            variant="outline"
            size="sm"
            onClick={() => setPage(page + 1)}
            disabled={page === data.total_pages}
          >
            Próxima
            <ChevronRight className="w-4 h-4" />
          </Button>
        </div>
      </div>
    </div>
  )
}
