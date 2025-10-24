'use client'

import { Button } from '@/components/ui/button'
import { Clock, Calendar } from 'lucide-react'

interface GranularityToggleProps {
  value: 'daily' | 'hourly'
  onChange: (value: 'daily' | 'hourly') => void
}

export function GranularityToggle({ value, onChange }: GranularityToggleProps) {
  return (
    <div className="flex rounded-md border border-gray-300 overflow-hidden">
      <Button
        variant={value === 'daily' ? 'default' : 'ghost'}
        size="sm"
        onClick={() => onChange('daily')}
        className="rounded-none border-0 flex-1"
      >
        <Calendar className="w-4 h-4 mr-2" />
        Diário
      </Button>
      <Button
        variant={value === 'hourly' ? 'default' : 'ghost'}
        size="sm"
        onClick={() => onChange('hourly')}
        className="rounded-none border-0 flex-1"
      >
        <Clock className="w-4 h-4 mr-2" />
        Horário
      </Button>
    </div>
  )
}
