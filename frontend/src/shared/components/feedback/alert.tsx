import type { ReactNode } from 'react'
import {
  AlertCircle,
  CheckCircle2,
  Info,
  TriangleAlert,
} from 'lucide-react'

import './alert.css'

export type AlertVariant =
  | 'success'
  | 'info'
  | 'warning'
  | 'danger'

interface AlertProps {
  variant?: AlertVariant
  title?: string
  description?: string
  children?: ReactNode
  action?: ReactNode
}

const icons = {
  success: CheckCircle2,
  info: Info,
  warning: TriangleAlert,
  danger: AlertCircle,
}

export function Alert({
  variant = 'info',
  title,
  description,
  children,
  action,
}: AlertProps) {
  const Icon = icons[variant]

  return (
    <div
      className={`ui-alert ui-alert--${variant}`}
      role={variant === 'danger' ? 'alert' : 'status'}
    >
      <span className="ui-alert__icon" aria-hidden="true">
        <Icon />
      </span>

      <div className="ui-alert__content">
        {title && (
          <h3 className="ui-alert__title">{title}</h3>
        )}

        {description && (
          <p className="ui-alert__description">
            {description}
          </p>
        )}

        {children}
      </div>

      {action && (
        <div className="ui-alert__action">
          {action}
        </div>
      )}
    </div>
  )
}
