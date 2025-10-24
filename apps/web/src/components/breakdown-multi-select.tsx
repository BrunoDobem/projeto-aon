'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Check, ChevronDown, X } from 'lucide-react'

interface BreakdownMultiSelectProps {
  value: string[]
  onChange: (value: string[]) => void
}

const breakdownOptions = [
  { value: 'age', label: 'Idade' },
  { value: 'gender', label: 'Gênero' },
  { value: 'region', label: 'Região' },
  { value: 'placement', label: 'Posicionamento' },
  { value: 'device', label: 'Dispositivo' }
]

export function BreakdownMultiSelect({ value, onChange }: BreakdownMultiSelectProps) {
  const [isOpen, setIsOpen] = useState(false)

  const handleToggle = (optionValue: string) => {
    if (value.includes(optionValue)) {
      onChange(value.filter(v => v !== optionValue))
    } else {
      onChange([...value, optionValue])
    }
  }

  const handleRemove = (optionValue: string) => {
    onChange(value.filter(v => v !== optionValue))
  }

  const getSelectedLabels = () => {
    return value.map(v => breakdownOptions.find(opt => opt.value === v)?.label).filter(Boolean)
  }

  return (
    <div className="relative">
      <Button
        variant="outline"
        onClick={() => setIsOpen(!isOpen)}
        className="w-full justify-between"
      >
        <span>
          {value.length === 0 
            ? 'Selecionar breakdowns' 
            : `${value.length} breakdown(s) selecionado(s)`
          }
        </span>
        <ChevronDown className="w-4 h-4" />
      </Button>

      {isOpen && (
        <Card className="absolute top-full left-0 right-0 z-50 mt-1">
          <CardContent className="p-4">
            <div className="space-y-2">
              {breakdownOptions.map((option) => (
                <label
                  key={option.value}
                  className="flex items-center space-x-2 cursor-pointer hover:bg-gray-50 p-2 rounded"
                >
                  <input
                    type="checkbox"
                    checked={value.includes(option.value)}
                    onChange={() => handleToggle(option.value)}
                    className="rounded border-gray-300"
                  />
                  <span className="text-sm">{option.label}</span>
                </label>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Tags dos selecionados */}
      {value.length > 0 && (
        <div className="flex flex-wrap gap-1 mt-2">
          {getSelectedLabels().map((label, index) => (
            <span
              key={index}
              className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-blue-100 text-blue-800"
            >
              {label}
              <button
                onClick={() => handleRemove(value[index])}
                className="ml-1 hover:text-blue-600"
              >
                <X className="w-3 h-3" />
              </button>
            </span>
          ))}
        </div>
      )}
    </div>
  )
}
