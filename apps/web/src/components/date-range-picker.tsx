'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Calendar, ChevronDown } from 'lucide-react'
import { getDateRangePresets } from '@/lib/utils'

interface DateRangePickerProps {
  from: string
  to: string
  onDateChange: (from: string, to: string) => void
}

export function DateRangePicker({ from, to, onDateChange }: DateRangePickerProps) {
  const [isOpen, setIsOpen] = useState(false)
  const presets = getDateRangePresets()

  const formatDateRange = (from: string, to: string) => {
    if (!from || !to) return 'Selecionar período'
    
    const fromDate = new Date(from)
    const toDate = new Date(to)
    
    if (fromDate.toDateString() === toDate.toDateString()) {
      return fromDate.toLocaleDateString('pt-BR')
    }
    
    return `${fromDate.toLocaleDateString('pt-BR')} - ${toDate.toLocaleDateString('pt-BR')}`
  }

  const handlePresetClick = (preset: { from: string; to: string }) => {
    onDateChange(preset.from, preset.to)
    setIsOpen(false)
  }

  const handleCustomDateChange = (field: 'from' | 'to', value: string) => {
    if (field === 'from') {
      onDateChange(value, to)
    } else {
      onDateChange(from, value)
    }
  }

  return (
    <div className="relative">
      <Button
        variant="outline"
        onClick={() => setIsOpen(!isOpen)}
        className="w-full justify-between"
      >
        <span className="flex items-center">
          <Calendar className="w-4 h-4 mr-2" />
          {formatDateRange(from, to)}
        </span>
        <ChevronDown className="w-4 h-4" />
      </Button>

      {isOpen && (
        <Card className="absolute top-full left-0 right-0 z-50 mt-1">
          <CardContent className="p-4">
            <div className="space-y-4">
              {/* Presets */}
              <div>
                <h4 className="text-sm font-medium text-gray-700 mb-2">Períodos Rápidos</h4>
                <div className="grid grid-cols-2 gap-2">
                  {Object.entries(presets).map(([key, preset]) => (
                    <Button
                      key={key}
                      variant="ghost"
                      size="sm"
                      onClick={() => handlePresetClick(preset)}
                      className="justify-start"
                    >
                      {preset.label}
                    </Button>
                  ))}
                </div>
              </div>

              {/* Datas customizadas */}
              <div className="border-t pt-4">
                <h4 className="text-sm font-medium text-gray-700 mb-2">Período Customizado</h4>
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className="block text-xs text-gray-500 mb-1">De</label>
                    <input
                      type="date"
                      value={from}
                      onChange={(e) => handleCustomDateChange('from', e.target.value)}
                      className="w-full px-2 py-1 text-sm border border-gray-300 rounded"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-500 mb-1">Até</label>
                    <input
                      type="date"
                      value={to}
                      onChange={(e) => handleCustomDateChange('to', e.target.value)}
                      className="w-full px-2 py-1 text-sm border border-gray-300 rounded"
                    />
                  </div>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
