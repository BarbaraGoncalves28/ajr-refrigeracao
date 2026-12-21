import { forwardRef, useId } from 'react'
import type {
  InputHTMLAttributes,
  ReactNode,
} from 'react'

import './styles/input.css'

export interface InputProps
  extends InputHTMLAttributes<HTMLInputElement> {
  label?: string
  helperText?: string
  error?: string
  leftIcon?: ReactNode
  rightIcon?: ReactNode
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  function Input(
    {
      label,
      helperText,
      error,
      leftIcon,
      rightIcon,
      required,
      disabled,
      id,
      className = '',
      ...props
    },
    ref,
  ) {
    const generatedId = useId()
    const inputId = id ?? props.name ?? generatedId

    const inputClasses = [
      'ui-input-field__input',
      leftIcon ? 'ui-input-field__input--with-left-icon' : '',
      rightIcon ? 'ui-input-field__input--with-right-icon' : '',
      error ? 'ui-input-field__input--error' : '',
      className,
    ]
      .filter(Boolean)
      .join(' ')

    return (
      <div className="ui-input-field">
        {label && (
          <label
            htmlFor={inputId}
            className="ui-input-field__label"
          >
            {label}
            {required && (
              <span className="ui-input-field__required">
                *
              </span>
            )}
          </label>
        )}

        <div className="ui-input-field__control">
          {leftIcon && (
            <span
              className="ui-input-field__icon ui-input-field__icon--left"
              aria-hidden="true"
            >
              {leftIcon}
            </span>
          )}

          <input
            {...props}
            ref={ref}
            id={inputId}
            required={required}
            disabled={disabled}
            className={inputClasses}
            aria-invalid={Boolean(error)}
            aria-describedby={
              error
                ? `${inputId}-error`
                : helperText
                  ? `${inputId}-helper`
                  : undefined
            }
          />

          {rightIcon && (
            <span
              className="ui-input-field__icon ui-input-field__icon--right"
              aria-hidden="true"
            >
              {rightIcon}
            </span>
          )}
        </div>

        {error ? (
          <span
            id={`${inputId}-error`}
            className="ui-input-field__error"
            role="alert"
          >
            {error}
          </span>
        ) : helperText ? (
          <span
            id={`${inputId}-helper`}
            className="ui-input-field__helper"
          >
            {helperText}
          </span>
        ) : null}
      </div>
    )
  },
)

Input.displayName = 'Input'
