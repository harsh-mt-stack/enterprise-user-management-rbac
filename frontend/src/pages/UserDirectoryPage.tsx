import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { Search, Users as UsersIcon, Eye, ChevronRight } from 'lucide-react';
import { useAuth } from '@/context/AuthContext';
import { useToast } from '@/context/ToastContext';
import {
  PageHeader,
  StatusBadge,
  EmptyState,
  LoadingState,
  ErrorState,
} from '@/components/ui';
import { friendlyError } from '@/lib/errors';
import type { User } from '@/types';

export function UserDirectoryPage() {
  const { listUsers, hasPermission } = useAuth();
  const toast = useToast();
  const [users, setUsers] = useState<User[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [query, setQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<'all' | 'active' | 'inactive'>('all');

  const load = async () => {
    setError(null);
    setUsers(null);
    try {
      const active = statusFilter === 'all' ? undefined : statusFilter === 'active';
      const data = await listUsers(active);      
      setUsers(data);
    } catch (err) {
      setError(friendlyError(err));
    }
  };

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter]);

  const filtered = useMemo(() => {
    if (!users) return [];
    const q = query.trim().toLowerCase();
    if (!q) return users;
    return users.filter((u) =>
      [u.name, u.email, String(u.id)].some((field) => field.toLowerCase().includes(q)),
    );
  }, [users, query]);

  const canEditOthers = hasPermission('update_user_info');

  return (
    <div className="space-y-8">
      <PageHeader
        title="User directory"
        description="All registered user accounts."
      />

      <section className="card overflow-hidden">
        <div className="flex flex-col gap-3 border-b border-slate-100 p-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="relative w-full sm:max-w-xs">
            <Search
              size={16}
              className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search name, email or ID…"
              className="input pl-9"
              aria-label="Search users"
            />
          </div>

          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value as 'all' | 'active' | 'inactive')}
            aria-label="Filter users by status"
            className="input"
          >
            <option value="all">All users</option>
            <option value="active">Active</option>
            <option value="inactive">Inactive</option>
          </select>

          <p className="text-xs text-slate-400">
            {users ? `${filtered.length} of ${users.length} users` : 'Loading…'}
          </p>
        </div>

        {error ? (
          <ErrorState message={error} onRetry={load} />
        ) : users === null ? (
          <LoadingState label="Loading users…" />
        ) : filtered.length === 0 ? (
          <EmptyState
            icon={<UsersIcon size={36} />}
            title={users.length === 0 ? 'No users yet' : 'No matching users'}
            description={
              users.length === 0
                ? 'There are no registered accounts to display.'
                : 'Try a different search term.'
            }
          />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-100 text-left text-xs font-medium uppercase tracking-wide text-slate-400">
                  <th className="px-6 py-3">ID</th>
                  <th className="px-6 py-3">Name</th>
                  <th className="px-6 py-3">Age</th>
                  <th className="px-6 py-3">Email</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-50">
                {filtered.map((u) => (
                  <tr key={u.id} className="hover:bg-slate-50/60">
                    <td className="px-6 py-3 font-mono text-xs text-slate-500">#{u.id}</td>
                    <td className="px-6 py-3 font-medium text-slate-800">{u.name}</td>
                    <td className="px-6 py-3 text-slate-600">{u.age}</td>
                    <td className="px-6 py-3 text-slate-600">{u.email}</td>
                    <td className="px-6 py-3">
                      <StatusBadge active={u.active} />
                    </td>
                    <td className="px-6 py-3">
                      <div className="flex items-center justify-end gap-2">
                        <Link
                          to={`/app/users/${u.id}`}
                          className="btn-ghost px-2 py-1 text-xs"
                        >
                          <Eye size={14} /> View
                        </Link>
                        {canEditOthers && (
                          <Link
                            to={`/app/users/${u.id}`}
                            className="btn-secondary px-2 py-1 text-xs"
                          >
                            Manage <ChevronRight size={14} />
                          </Link>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
