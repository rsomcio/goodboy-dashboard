import { useEffect, useRef, useState } from 'react'
import { ChevronDown } from 'lucide-react'
import { formatDateInputValue } from '../lib/format'

export type DatePreset = '7d' | '30d' | '90d' | 'all' | 'custom'

export interface DateRange {
  preset: DatePreset
  startDate?: string
  endDate?: string
}

interface DateRangeFilterProps {
  value: DateRange
  onChange: (range: DateRange) => void
}

const PRESET_LABELS: Record<DatePreset, string> = {
  '7d': 'Last 7 Days',
  '30d': 'Last 30 Days',
  '90d': 'Last 90 Days',
  all: 'All Time',
  custom: 'Custom Range',
}

function presetToRange(preset: DatePreset): { startDate?: string; endDate?: string } {
  if (preset === 'all') return {}
  const days = preset === '7d' ? 7 : preset === '30d' ? 30 : 90
  const end = new Date()
  const start = new Date()
  start.setDate(start.getDate() - days)
  return {
    startDate: `${formatDateInputValue(start)}T00:00:00Z`,
    endDate: `${formatDateInputValue(end)}T23:59:59Z`,
  }
}

export function DateRangeFilter({ value, onChange }: DateRangeFilterProps) {
  const [open, setOpen] = useState(false)
  const [customStart, setCustomStart] = useState(value.startDate?.slice(0, 10) ?? '')
  const [customEnd, setCustomEnd] = useState(value.endDate?.slice(0, 10) ?? '')
  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  function selectPreset(preset: DatePreset) {
    if (preset === 'custom') {
      // keep panel open so the user can pick dates
      onChange({ preset, startDate: value.startDate, endDate: value.endDate })
      return
    }
    onChange({ preset, ...presetToRange(preset) })
    setOpen(false)
  }

  function applyCustomRange() {
    if (!customStart || !customEnd) return
    onChange({
      preset: 'custom',
      startDate: `${customStart}T00:00:00Z`,
      endDate: `${customEnd}T23:59:59Z`,
    })
    setOpen(false)
  }

  return (
    <div className="date-filter" ref={containerRef}>
      <button
        type="button"
        className="filter-chip"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
      >
        {PRESET_LABELS[value.preset]}
        <ChevronDown size={14} />
      </button>

      {open && (
        <div className="date-filter-panel">
          {(['7d', '30d', '90d', 'all', 'custom'] as DatePreset[]).map((preset) => (
            <button
              key={preset}
              type="button"
              className={`date-filter-option ${value.preset === preset ? 'active' : ''}`}
              onClick={() => selectPreset(preset)}
            >
              {PRESET_LABELS[preset]}
            </button>
          ))}

          {value.preset === 'custom' && (
            <div className="date-filter-custom">
              <label className="date-filter-label">
                Start
                <input
                  type="date"
                  value={customStart}
                  onChange={(e) => setCustomStart(e.target.value)}
                />
              </label>
              <label className="date-filter-label">
                End
                <input
                  type="date"
                  value={customEnd}
                  onChange={(e) => setCustomEnd(e.target.value)}
                />
              </label>
              <button
                type="button"
                className="btn-secondary date-filter-apply"
                onClick={applyCustomRange}
                disabled={!customStart || !customEnd}
              >
                Apply
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
