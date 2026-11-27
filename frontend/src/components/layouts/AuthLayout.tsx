import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { ShieldCheck } from 'lucide-react';

interface AuthLayoutProps {
  title: string;
  subtitle?: string;
  children: ReactNode;
  footer?: ReactNode;
}

export function AuthLayout({ title, subtitle, children, footer }: AuthLayoutProps) {
  return (
    <div className="flex min-h-screen flex-col bg-slate-50 lg:grid lg:grid-cols-2">
      {/* Brand panel */}
      <div className="relative hidden flex-col justify-between overflow-hidden bg-brand-700 p-10 text-white lg:flex">
        <div className="flex items-center gap-2.5">
          <ShieldCheck size={26} />
          <span className="text-lg font-semibold tracking-tight">Access</span>
        </div>
        <div className="max-w-sm">
          <h2 className="text-2xl font-semibold leading-tight">
            User management and role-based access control.
          </h2>
          <p className="mt-3 text-sm text-brand-100">
            A clean administration console for accounts, roles and permissions.
          </p>
        </div>
        <p className="text-xs text-brand-200">© {new Date().getFullYear()} Access. All rights reserved.</p>
        <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-brand-500/30 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-32 -left-16 h-72 w-72 rounded-full bg-brand-800/40 blur-3xl" />
      </div>

      {/* Form panel */}
      <div className="flex flex-1 items-center justify-center px-6 py-12">
        <div className="w-full max-w-sm">
          <div className="mb-8 flex items-center gap-2.5 lg:hidden">
            <ShieldCheck size={24} className="text-brand-600" />
            <span className="text-lg font-semibold tracking-tight text-slate-900">Access</span>
          </div>
          <h1 className="text-2xl font-semibold text-slate-900">{title}</h1>
          {subtitle && <p className="mt-2 text-sm text-slate-500">{subtitle}</p>}
          <div className="mt-8">{children}</div>
          {footer && <div className="mt-6 text-center text-sm text-slate-500">{footer}</div>}
        </div>
      </div>
    </div>
  );
}

export function AuthLink({ to, children }: { to: string; children: ReactNode }) {
  return (
    <Link to={to} className="font-medium text-brand-600 hover:text-brand-700 hover:underline">
      {children}
    </Link>
  );
}
