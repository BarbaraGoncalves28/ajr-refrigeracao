
import { Snowflake } from 'lucide-react'

interface BrandMarkProps {
  compact?: boolean
}

export function BrandMark({ compact = false }: BrandMarkProps) {
  return (
    <div className="brand-mark">
      <div className="brand-mark__symbol">
        <Snowflake size={compact ? 22 : 28} strokeWidth={1.8} />
      </div>

      <div className="brand-mark__text">
        <span className="brand-mark__name">AJR</span>
        <span className="brand-mark__subtitle">REFRIGERAÇÃO</span>
      </div>
    </div>
  )
}
