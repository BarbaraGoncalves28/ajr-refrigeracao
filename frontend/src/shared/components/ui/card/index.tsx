import type { HTMLAttributes, ReactNode } from 'react'

import './styles/card.css'

export type CardVariant =
  | 'default'
  | 'metric'
  | 'interactive'
  | 'status'

export interface CardProps extends HTMLAttributes<HTMLDivElement> {
  variant?: CardVariant
  title?: string
  description?: string
  headerAction?: ReactNode
  footer?: ReactNode
  compact?: boolean
  children: ReactNode
}

export function Card({
  variant = 'default',
  title,
  description,
  headerAction,
  footer,
  compact = false,
  children,
  className = '',
  ...props
}: CardProps) {
  const cardClasses = [
    'ui-card',
    `ui-card--${variant}`,
    compact ? 'ui-card--compact' : '',
    className,
  ]
    .filter(Boolean)
    .join(' ')

  return (
    <div className={cardClasses} {...props}>
      {(title || description || headerAction) && (
        <header className="ui-card__header">
          <div className="ui-card__heading">
            {title && (
              <h3 className="ui-card__title">{title}</h3>
            )}

            {description && (
              <p className="ui-card__description">
                {description}
              </p>
            )}
          </div>

          {headerAction && (
            <div className="ui-card__header-action">
              {headerAction}
            </div>
          )}
        </header>
      )}

      <div className="ui-card__content">
        {children}
      </div>

      {footer && (
        <footer className="ui-card__footer">
          {footer}
        </footer>
      )}
    </div>
  )
}
