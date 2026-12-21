import type { HTMLAttributes, ReactNode } from 'react'

import './styles/badge.css'

export type BadgeVariant =
  | 'success'
  | 'warning'
  | 'danger'
  | 'info'
  | 'neutral'

export type BadgeSize = 'sm' | 'md'

export interface BadgeProps
  extends HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant
  size?: BadgeSize
  indicator?: boolean
  children: ReactNode
}

export function Badge({
  variant = 'neutral',
  size = 'md',
  indicator = false,
  children,
  className = '',
  ...props
}: BadgeProps) {
  const badgeClasses = [
    'ui-badge',
    `ui-badge--${variant}`,
    `ui-badge--${size}`,
    className,
  ]
    .filter(Boolean)
    .join(' ')

  return (
    <span className={badgeClasses} {...props}>
      {indicator && (
        <span
          className="ui-badge__indicator"
          aria-hidden="true"
        />
      )}

      {children}
    </span>
  )
}
