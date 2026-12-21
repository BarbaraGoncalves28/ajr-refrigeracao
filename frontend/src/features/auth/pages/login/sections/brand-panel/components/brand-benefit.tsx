
import type { ReactNode } from 'react'

interface BrandBenefitProps {
  icon: ReactNode
  title: string
  description: string
}

export function BrandBenefit({
  icon,
  title,
  description,
}: BrandBenefitProps) {
  return (
    <div className="brand-benefit">
      <div className="brand-benefit__icon">
        {icon}
      </div>

      <div className="brand-benefit__content">
        <h3>{title}</h3>
        <p>{description}</p>
      </div>
    </div>
  )
}
