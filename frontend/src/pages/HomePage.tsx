import { Link } from 'react-router-dom';
import { User as UserIcon, Users, ShieldCheck, ArrowRight } from 'lucide-react';
import { useAuth } from '@/context/AuthContext';
import { PageHeader, RoleBadge } from '@/components/ui';
import type { Permission } from '@/types';

interface QuickLink {
  to: string;
  label: string;
  description: string;
  icon: typeof UserIcon;
  permission?: Permission;
}

const QUICK_LINKS: QuickLink[] = [
  {
    to: '/app/profile',
    label: 'My profile',
    description: 'View and update your personal information.',
    icon: UserIcon,
    permission: 'view_own_profile',
  },
  {
    to: '/app/users',
    label: 'User directory',
    description: 'Browse and manage all user accounts.',
    icon: Users,
    permission: 'view_all_users_profile',
  },
];

export function HomePage() {
  const { user, hasPermission } = useAuth();
  const links = QUICK_LINKS.filter((l) => !l.permission || hasPermission(l.permission));
  const firstName = user?.name?.split(' ')[0] ?? 'there';

  return (
    <div className="space-y-8">
      <PageHeader
        title={`Welcome, ${firstName}`}
        description="Your account overview and quick access to available actions."
      />

      <section className="card p-6">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-400">Your account</h2>
        <dl className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <InfoItem label="Name" value={user?.name} />
          <InfoItem label="Email" value={user?.email} />
          <InfoItem label="Status" value={user?.active ? 'Active' : 'Inactive'} />
          <div>
            <dt className="text-xs font-medium uppercase tracking-wide text-slate-400">Roles</dt>
            <dd className="mt-1.5 flex flex-wrap gap-1.5">
              {user && user.roles.length > 0 ? (
                user.roles.map((r) => <RoleBadge key={r} role={r} />)
              ) : (
                <span className="text-sm text-slate-400">No roles assigned</span>
              )}
            </dd>
          </div>
        </dl>
      </section>

      {links.length > 0 && (
        <section>
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-400">
            Quick access
          </h2>
          <div className="grid gap-4 sm:grid-cols-2">
            {links.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                className="card group flex items-start gap-4 p-5 transition-shadow hover:shadow-card-hover"
              >
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-brand-50 text-brand-600">
                  <link.icon size={20} />
                </div>
                <div className="flex-1">
                  <h3 className="font-medium text-slate-900">{link.label}</h3>
                  <p className="mt-1 text-sm text-slate-500">{link.description}</p>
                </div>
                <ArrowRight
                  size={18}
                  className="mt-1 text-slate-300 transition-colors group-hover:text-brand-500"
                />
              </Link>
            ))}
          </div>
        </section>
      )}

      {links.length === 0 && (
        <section className="card flex flex-col items-center px-6 py-12 text-center">
          <ShieldCheck size={28} className="mb-3 text-slate-300" />
          <p className="text-sm text-slate-500">
            Your account does not currently have access to any management features.
          </p>
        </section>
      )}
    </div>
  );
}

function InfoItem({ label, value }: { label: string; value?: string }) {
  return (
    <div>
      <dt className="text-xs font-medium uppercase tracking-wide text-slate-400">{label}</dt>
      <dd className="mt-1.5 text-sm text-slate-800">{value ?? '—'}</dd>
    </div>
  );
}
