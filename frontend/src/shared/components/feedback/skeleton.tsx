import type { HTMLAttributes } from 'react'

import './skeleton.css'

export type SkeletonVariant =
  | 'text'
  | 'title'
  | 'avatar'
  | 'card'

interface SkeletonProps
  extends HTMLAttributes<HTMLSpanElement> {
  variant?: SkeletonVariant
  width?: string | number
  height?: string | number
}

export function Skeleton({
  variant = 'text',
  width,
  height,
  className = '',
  style,
  ...props
}: SkeletonProps) {
  return (
    <span
      aria-hidden="true"
      className={[
        'ui-skeleton',
        `ui-skeleton--${variant}`,
        className,
      ].filter(Boolean).join(' ')}
      style={{
        ...style,
        width: width ?? style?.width,
        height: height ?? style?.height,
      }}
      {...props}
    />
  )
}
