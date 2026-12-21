import type { ReactNode } from 'react'
import { Inbox } from 'lucide-react'

import './empty-state.css'

interface EmptyStateProps {
  title: string
  description?: string
  icon?: ReactNode
  action?: ReactNode
}

export function EmptyState({
  title,
  description,
  icon,
  action,
}: EmptyStateProps) {
  return (
    <div className="ui-empty-state">
      <div className="ui-empty-state__icon" aria-hidden="true">
        {icon ?? <Inbox />}
      </div>

      <h3 className="ui-empty-state__title">
        {title}
      </h3>

      {description && (
        <p className="ui-empty-state__description">
          {description}
        </p>
      )}

      {action && (
        <div className="ui-empty-state__action">
          {action}
        </div>
      )}
    </div>
  )
}
