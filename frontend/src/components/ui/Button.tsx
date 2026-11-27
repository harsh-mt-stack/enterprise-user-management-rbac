import { forwardRef, type ButtonHTMLAttributes } from 'react';
import { Spinner } from '@/components/ui';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  loading?: boolean;
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost';
}

const VARIANT_CLASS: Record<NonNullable<ButtonProps['variant']>, string> = {
  primary: 'btn-primary',
  secondary: 'btn-secondary',
  danger: 'btn-danger',
  ghost: 'btn-ghost',
};

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ loading, variant = 'primary', className = '', children, disabled, ...props }, ref) => {
    return (
      <button
        ref={ref}
        className={`${VARIANT_CLASS[variant]} ${className}`}
        disabled={disabled || loading}
        {...props}
      >
        {loading && <Spinner size={16} className="text-current" />}
        {children}
      </button>
    );
  },
);
Button.displayName = 'Button';
