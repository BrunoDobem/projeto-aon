'use client'

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { TimeSeriesResponse } from '@/types'
import { formatNumber, formatCurrency } from '@/lib/utils'

interface TimeSeriesChartProps {
  data?: TimeSeriesResponse[]
  metrics: string[]
  isLoading: boolean
}

export function TimeSeriesChart({ data, metrics, isLoading }: TimeSeriesChartProps) {
  if (isLoading) {
    return (
      <div className="h-80 flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (!data || data.length === 0) {
    return (
      <div className="h-80 flex items-center justify-center text-gray-500">
        Nenhum dado disponível
      </div>
    )
  }

  // Combinar dados de todas as métricas
  const chartData = data.reduce((acc, metricData) => {
    metricData.data.forEach(point => {
      const existingPoint = acc.find(p => p.timestamp === point.timestamp)
      if (existingPoint) {
        existingPoint[metricData.metric] = point.value
      } else {
        acc.push({
          timestamp: point.timestamp,
          [metricData.metric]: point.value
        })
      }
    })
    return acc
  }, [] as any[])

  // Ordenar por timestamp
  chartData.sort((a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime())

  const formatXAxisLabel = (timestamp: string) => {
    const date = new Date(timestamp)
    return date.toLocaleDateString('pt-BR', { 
      day: '2-digit', 
      month: '2-digit' 
    })
  }

  const formatTooltipValue = (value: number, metric: string) => {
    if (metric === 'spend' || metric === 'revenue') {
      return formatCurrency(value)
    }
    return formatNumber(value)
  }

  const colors = [
    '#3B82F6', // blue
    '#EF4444', // red
    '#10B981', // green
    '#F59E0B', // yellow
    '#8B5CF6', // purple
    '#06B6D4', // cyan
  ]

  return (
    <div className="h-80">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis 
            dataKey="timestamp"
            tickFormatter={formatXAxisLabel}
            tick={{ fontSize: 12 }}
          />
          <YAxis tick={{ fontSize: 12 }} />
          <Tooltip
            labelFormatter={(timestamp) => 
              new Date(timestamp).toLocaleDateString('pt-BR', {
                day: '2-digit',
                month: '2-digit',
                year: 'numeric'
              })
            }
            formatter={(value: number, name: string) => [
              formatTooltipValue(value, name),
              name
            ]}
          />
          <Legend />
          {metrics.map((metric, index) => (
            <Line
              key={metric}
              type="monotone"
              dataKey={metric}
              stroke={colors[index % colors.length]}
              strokeWidth={2}
              dot={{ r: 4 }}
              activeDot={{ r: 6 }}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
