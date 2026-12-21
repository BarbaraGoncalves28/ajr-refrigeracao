import './spinner.css'

export type SpinnerSize = 'sm' | 'md' | 'lg'

interface SpinnerProps {
  size?: SpinnerSize
  light?: boolean
  label?: string
  fullPage?: boolean
}

export function Spinner({
  size = 'md',
  light = false,
  label,
  fullPage = false,
}: SpinnerProps) {
  const spinner = (
    <span
      className={[
        'ui-spinner',
        `ui-spinner--${size}`,
        light ? 'ui-spinner--light' : '',
      ].filter(Boolean).join(' ')}
      role="status"
      aria-label={label || 'Carregando'}
    />
  )

  if (fullPage) {
    return (
      <div className="ui-spinner__container">
        {spinner}
        {label && <span>{label}</span>}
      </div>
    )
  }

  return spinner
}
