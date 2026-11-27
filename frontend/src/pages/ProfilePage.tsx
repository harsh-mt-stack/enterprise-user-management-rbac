import { useState, type FormEvent } from 'react';
import { Save } from 'lucide-react';
import { useAuth } from '@/context/AuthContext';
import { useToast } from '@/context/ToastContext';
import { api } from '@/services/api';
import { friendlyError } from '@/lib/errors';
import { Button } from '@/components/ui/Button';
import { TextField } from '@/components/ui/Field';
import { PageHeader, RoleBadge, StatusBadge } from '@/components/ui';
import { ApiClientError } from '@/services/api';

export function ProfilePage() {
  const { user, hasPermission, refreshUser } = useAuth();
  const toast = useToast();

  const canEdit = hasPermission('update_own_profile');

  const [name, setName] = useState(user?.name ?? '');
  const [age, setAge] = useState(user?.age != null ? String(user.age) : '');
  const [errors, setErrors] = useState<{ name?: string; age?: string }>({});
  const [saving, setSaving] = useState(false);

  const handleSave = async (e: FormEvent) => {
    e.preventDefault();
    const errs: { name?: string; age?: string } = {};
    if (!name.trim()) errs.name = 'Name is required.';
    const n = Number(age);
    if (!age) errs.age = 'Age is required.';
    else if (!Number.isInteger(n)) errs.age = 'Age must be a whole number.';
    else if (n < 13 || n > 120) errs.age = 'Enter a valid age.';
    setErrors(errs);
    if (Object.keys(errs).length > 0) return;

    setSaving(true);
    try {
      if (!user) throw new Error('No user session.');
      await api.updateUser(user.id, { name: name.trim(), age: Number(age) });
      await refreshUser();
      toast.push('success', 'Profile updated.');
    } catch (err) {
      const msg =
        err instanceof ApiClientError && err.status === 422
          ? err.message
          : friendlyError(err);
      toast.push('error', msg);
    } finally {
      setSaving(false);
    }
  };

  if (!user) return null;

  return (
    <div className="space-y-8">
      <PageHeader
        title="My profile"
        description="Your personal account information."
      />

      <section className="card overflow-hidden">
        <div className="border-b border-slate-100 px-6 py-4">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-400">
            Account details
          </h2>
        </div>
        <dl className="grid gap-px bg-slate-100 sm:grid-cols-2">
          <DetailRow label="User ID" value={String(user.id)} />
          <DetailRow label="Email" value={user.email} />
          <DetailRow
            label="Status"
            value={<StatusBadge active={user.active} />}
          />
          <DetailRow
            label="Roles"
            value={
              user.roles.length > 0 ? (
                <span className="flex flex-wrap gap-1.5">
                  {user.roles.map((r) => (
                    <RoleBadge key={r} role={r} />
                  ))}
                </span>
              ) : (
                <span className="text-sm text-slate-400">No roles assigned</span>
              )
            }
          />
        </dl>
      </section>

      {canEdit && (
        <section className="card p-6">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-400">
            Edit profile
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            You can update your name and age. Email cannot be changed.
          </p>
          <form onSubmit={handleSave} noValidate className="mt-6 max-w-md space-y-4">
            <TextField
              label="Name"
              name="name"
              value={name}
              onChange={(e) => {
                setName(e.target.value);
                setErrors((x) => ({ ...x, name: undefined }));
              }}
              error={errors.name}
            />
            <TextField
              label="Age"
              name="age"
              type="number"
              inputMode="numeric"
              min={13}
              max={120}
              value={age}
              onChange={(e) => {
                setAge(e.target.value);
                setErrors((x) => ({ ...x, age: undefined }));
              }}
              error={errors.age}
            />
            <div className="flex items-center gap-3">
              <Button type="submit" loading={saving}>
                <Save size={16} /> Save changes
              </Button>
              <Button
                type="button"
                variant="secondary"
                onClick={() => {
                  setName(user.name);
                  setAge(String(user.age));
                  setErrors({});
                }}
              >
                Reset
              </Button>
            </div>
          </form>
        </section>
      )}

      {!canEdit && (
        <section className="card p-6 text-sm text-slate-500">
          You do not have permission to edit your profile.
        </section>
      )}
    </div>
  );
}

function DetailRow({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="bg-white px-6 py-4">
      <dt className="text-xs font-medium uppercase tracking-wide text-slate-400">{label}</dt>
      <dd className="mt-1.5 text-sm text-slate-800">{value}</dd>
    </div>
  );
}
