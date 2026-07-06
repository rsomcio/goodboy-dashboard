import { useEffect, useRef, useState } from 'react'
import { ChevronDown } from 'lucide-react'

export type DeviceValue = 'all' | 'iPad' | 'Square Register 2464' | 'unknown'

interface DeviceFilterProps {
  value: DeviceValue
  onChange: (device: DeviceValue) => void
}

const DEVICE_LABELS: Record<DeviceValue, string> = {
  all: 'All Devices',
  iPad: 'iPad',
  'Square Register 2464': 'Square Register 2464',
  unknown: 'Unknown',
}

const DEVICE_OPTIONS: DeviceValue[] = ['all', 'iPad', 'Square Register 2464', 'unknown']

export function DeviceFilter({ value, onChange }: DeviceFilterProps) {
  const [open, setOpen] = useState(false)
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

  function selectDevice(device: DeviceValue) {
    onChange(device)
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
        {DEVICE_LABELS[value]}
        <ChevronDown size={14} />
      </button>

      {open && (
        <div className="date-filter-panel">
          {DEVICE_OPTIONS.map((device) => (
            <button
              key={device}
              type="button"
              className={`date-filter-option ${value === device ? 'active' : ''}`}
              onClick={() => selectDevice(device)}
            >
              {DEVICE_LABELS[device]}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
