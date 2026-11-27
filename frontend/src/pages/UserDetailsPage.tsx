import { useCallback, useEffect, useMemo, useState, type FormEvent } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  Save,
  UserCog,
  Trash2,
  Power,
  Plus,
  X,
} from 'lucide-react';
import { useAuth } from '@/context/AuthContext';
import { useToast } from '@/context/ToastContext';
import { api, ApiClientError } from '@/services/api';
import { friendlyError, isStatus } from '@/lib/errors';
import { Button } from '@/components/ui/Button';
import { TextField } from '@/components/ui/Field';
import { ConfirmDialog } from '@/components/ui/ConfirmDialog';
import {
  PageHeader,
  RoleBadge,
  StatusBadge,
  Spinner,
  ErrorState,
  EmptyState,
  LoadingState,
} from '@/components/ui';
import type { Role, User, UserRolesResponse } from '@/types';
import { ALL_ROLES } from '@/types';

export function UserDetailsPage() {
  const { id } = useParams<{ id: string }>();
  const userId = Number(id);
  const navigate = useNavigate();
  const toast = useToast();
  const {
    user: currentUser,
    hasPermission,
    getUserRoles,
    updateUserRolesCache,
  } = useAuth();

  const canUpdateInfo = hasPermission('update_user_info');
  const canDeactivate = hasPermission('deactivate_users');
  const canDelete = hasPermission('delete_users');
  const canModifyRoles = hasPermission('modify_user_roles');

  const [target, setTarget] = useState<User | null>(null);
  const [rolesResp, setRolesResp] = useState<UserRolesResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  // Roles load independently so a failed /roles request never blocks the
  // user details view. rolesLoading | rolesError track that sub-request.
  const [rolesLoading, setRolesLoading] = useState(true);
  const [rolesError, setRolesError] = useState<string | null>(null);

  // edit form
  const [editName, setEditName] = useState('');
  const [editAge, setEditAge] = useState('');
  const [editErrors, setEditErrors] = useState<{ name?: string; age?: string }>({});
  const [savingEdit, setSavingEdit] = useState(false);

  // dialogs
  const [statusDialog, setStatusDialog] = useState(false);
  const [statusBusy, setStatusBusy] = useState(false);
  const [deleteDialog, setDeleteDialog] = useState(false);
  const [deleteBusy, setDeleteBusy] = useState(false);
  const [roleDialog, setRoleDialog] = useState<{ role: Role; operation: 'add' | 'delete' } | null>(null);
  const [roleBusy, setRoleBusy] = useState(false);

  const isSelf = currentUser?.id === userId;

  const loadUser = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const u = await api.getUser(userId);
      setTarget(u);
      setEditName(u.name);
      setEditAge(String(u.age));
    } catch (err) {
      if (isStatus(err, 404)) {
        setError('This user could not be found.');
      } else {
        setError(friendlyError(err));
      }
    } finally {
      setLoading(false);
    }
  }, [userId]);

  const loadRoles = useCallback(async () => {
    setRolesLoading(true);
    setRolesError(null);
    try {
      const r = await getUserRoles(userId);
      setRolesResp(r);
    } catch (err) {
      setRolesError(friendlyError(err));
      setRolesResp(null);
    } finally {
      setRolesLoading(false);
    }
  }, [userId, getUserRoles]);

  useEffect(() => {
    if (!Number.isFinite(userId)) {
      setError('Invalid user ID.');
      setLoading(false);
      setRolesLoading(false);
      return;
    }
    void loadUser();
    void loadRoles();
  }, [userId, loadUser, loadRoles]);

  const assignedRoles = rolesResp?.roles ?? [];
  const availableRoles = useMemo(
    () => ALL_ROLES.filter((r) => !assignedRoles.includes(r)),
    [assignedRoles],
  );

  const handleSaveEdit = async (e: FormEvent) => {
    e.preventDefault();
    const errs: { name?: string; age?: string } = {};
    if (!editName.trim()) errs.name = 'Name is required.';
    const n = Number(editAge);
    if (!editAge) errs.age = 'Age is required.';
    else if (!Number.isInteger(n) || n < 13 || n > 120) errs.age = 'Enter a valid age.';
    setEditErrors(errs);
    if (Object.keys(errs).length > 0) return;

    setSavingEdit(true);
    try {
      const updated = await api.updateUser(userId, {
        name: editName.trim(),
        age: Number(editAge),
      });
      setTarget(updated);
      toast.push('success', 'User information updated.');
    } catch (err) {
      toast.push('error', friendlyError(err));
    } finally {
      setSavingEdit(false);
    }
  };

  const confirmStatusChange = async () => {
    if (!target) return;
    setStatusBusy(true);
    const nextStatus = target.active ? 'deactivate' : 'reactivate';
    try {
      const updated = await api.changeStatus({ id: userId, status: nextStatus });
      setTarget(updated);
      toast.push('success', `Account ${nextStatus === 'deactivate' ? 'deactivated' : 'reactivated'}.`);
      setStatusDialog(false);
    } catch (err) {
      toast.push('error', friendlyError(err));
    } finally {
      setStatusBusy(false);
    }
  };

  const confirmDelete = async () => {
    setDeleteBusy(true);
    try {
      await api.deleteUser(userId);
      toast.push('success', 'User deleted.');
      navigate('/app/users');
    } catch (err) {
      let msg = friendlyError(err);
      if (err instanceof ApiClientError && err.status === 422) {
        msg = err.message || 'This user cannot be deleted.';
      }
      toast.push('error', msg);
      setDeleteBusy(false);
    }
  };

  const confirmRoleChange = async () => {
    if (!roleDialog) return;
    setRoleBusy(true);
    try {
      await api.modifyRole({
        id: userId,
        role: roleDialog.role,
        operation: roleDialog.operation,
      });
      const next = roleDialog.operation === 'add'
        ? [...assignedRoles, roleDialog.role]
        : assignedRoles.filter((r) => r !== roleDialog.role);
      updateUserRolesCache(userId, next);
      setRolesResp({ user_id: userId, roles: next });
      toast.push(
        'success',
        `Role ${roleDialog.role} ${roleDialog.operation === 'add' ? 'added' : 'removed'}.`,
      );
      setRoleDialog(null);
    } catch (err) {
      let msg = friendlyError(err);
      if (err instanceof ApiClientError && (err.status === 409 || err.status === 422)) {
        msg = err.message;
      }
      toast.push('error', msg);
    } finally {
      setRoleBusy(false);
    }
  };

  const retryRoles = () => void loadRoles();

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24">
        <Spinner size={28} />
      </div>
    );
  }

  if (error || !target) {
    return (
      <div className="space-y-6">
        <BackLink />
        <div className="card">
          {error ? <ErrorState message={error} onRetry={loadUser} /> : <EmptyState title="User not found" />}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <Link
          to="/app/users"
          className="inline-flex items-center gap-1.5 text-sm text-slate-500 hover:text-slate-700"
        >
          <ArrowLeft size={16} /> Back to directory
        </Link>
        <PageHeader
          title={target.name}
          description={`User #${target.id}`}
          actions={<StatusBadge active={target.active} />}
        />
      </div>

      {/* Details */}
      <section className="card overflow-hidden">
        <div className="border-b border-slate-100 px-6 py-4">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-400">
            Account information
          </h2>
        </div>
        <dl className="grid gap-px bg-slate-100 sm:grid-cols-2">
          <DetailRow label="User ID" value={`#${target.id}`} />
          <DetailRow label="Name" value={target.name} />
          <DetailRow label="Age" value={String(target.age)} />
          <DetailRow label="Email" value={target.email} />
          <DetailRow label="Status" value={<StatusBadge active={target.active} />} />
          <DetailRow
            label="Roles"
            value={
              rolesLoading ? (
                <span className="inline-flex items-center gap-2 text-sm text-slate-400">
                  <Spinner size={14} /> Loading roles…
                </span>
              ) : rolesError ? (
                <span className="inline-flex items-center gap-2 text-sm text-red-600">
                  {rolesError}
                  <button onClick={retryRoles} className="text-xs font-medium text-brand-600 hover:underline">
                    Retry
                  </button>
                </span>
              ) : assignedRoles.length > 0 ? (
                <span className="flex flex-wrap gap-1.5">
                  {assignedRoles.map((r) => (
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

      {/* Edit info */}
      {canUpdateInfo && (
        <section className="card p-6">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-400">
            Edit user information
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Update this user's name and age. Email cannot be changed.
          </p>
          <form onSubmit={handleSaveEdit} noValidate className="mt-6 max-w-md space-y-4">
            <TextField
              label="Name"
              name="name"
              value={editName}
              onChange={(e) => {
                setEditName(e.target.value);
                setEditErrors((x) => ({ ...x, name: undefined }));
              }}
              error={editErrors.name}
            />
            <TextField
              label="Age"
              name="age"
              type="number"
              min={13}
              max={120}
              value={editAge}
              onChange={(e) => {
                setEditAge(e.target.value);
                setEditErrors((x) => ({ ...x, age: undefined }));
              }}
              error={editErrors.age}
            />
            <Button type="submit" loading={savingEdit}>
              <Save size={16} /> Save changes
            </Button>
          </form>
        </section>
      )}

      {/* Role administration */}
      {canModifyRoles && (
        <section className="card p-6">
          <div className="flex items-center gap-2">
            <UserCog size={18} className="text-brand-600" />
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-400">
              Role administration
            </h2>
          </div>
          <p className="mt-1 text-sm text-slate-500">
            Assign or remove roles for this user. Supported roles: admin, support_agent, user.
          </p>

          {rolesLoading ? (
            <div className="mt-5">
              <LoadingState label="Loading roles…" />
            </div>
          ) : rolesError ? (
            <div className="mt-5">
              <ErrorState message={`Could not load this user's roles. ${rolesError}`} onRetry={retryRoles} />
            </div>
          ) : (
            <>
              <div className="mt-5">
                <h3 className="text-xs font-medium uppercase tracking-wide text-slate-400">
                  Assigned roles
                </h3>
                <div className="mt-2 flex flex-wrap items-center gap-2">
                  {assignedRoles.length > 0 ? (
                    assignedRoles.map((role) => (
                      <span
                        key={role}
                        className="inline-flex items-center gap-1.5 rounded-full bg-slate-50 py-1 pl-3 pr-1.5 text-sm"
                      >
                        <RoleBadge role={role} />
                        <button
                          onClick={() => setRoleDialog({ role, operation: 'delete' })}
                          className="flex h-5 w-5 items-center justify-center rounded-full text-slate-400 hover:bg-red-50 hover:text-red-600"
                          aria-label={`Remove ${role} role`}
                        >
                          <X size={12} />
                        </button>
                      </span>
                    ))
                  ) : (
                    <span className="text-sm text-slate-400">No roles currently assigned.</span>
                  )}
                </div>
              </div>

              <div className="mt-5">
                <h3 className="text-xs font-medium uppercase tracking-wide text-slate-400">
                  Add a role
                </h3>
                {availableRoles.length > 0 ? (
                  <div className="mt-2 flex flex-wrap gap-2">
                    {availableRoles.map((role) => (
                      <button
                        key={role}
                        onClick={() => setRoleDialog({ role, operation: 'add' })}
                        className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-sm text-slate-600 hover:border-brand-300 hover:bg-brand-50 hover:text-brand-700"
                      >
                        <Plus size={14} /> {role}
                      </button>
                    ))}
                  </div>
                ) : (
                  <p className="mt-2 text-sm text-slate-400">All available roles are already assigned.</p>
                )}
              </div>
            </>
          )}
        </section>
      )}

      {/* Danger zone */}
      {(canDeactivate || canDelete) && (
        <section className="card border-red-200 p-6">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-red-500">
            Account status
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Activate or deactivate this account, or permanently delete it.
          </p>

          <div className="mt-5 flex flex-wrap gap-3">
            {canDeactivate && (
              <Button
                variant={target.active ? 'danger' : 'primary'}
                onClick={() => setStatusDialog(true)}
              >
                <Power size={16} />
                {target.active ? 'Deactivate account' : 'Reactivate account'}
              </Button>
            )}
            {canDelete && (
              <Button
                variant="danger"
                disabled={target.active}
                title={target.active ? 'Only inactive accounts can be deleted' : undefined}
                onClick={() => setDeleteDialog(true)}
              >
                <Trash2 size={16} /> Delete account
              </Button>
            )}
            {isSelf && (
              <p className="basis-full text-xs text-slate-400">
                Some operations on your own account may be restricted by the backend.
              </p>
            )}
          </div>
        </section>
      )}

      {/* Dialogs */}
      <ConfirmDialog
        open={statusDialog}
        title={target.active ? 'Deactivate this account?' : 'Reactivate this account?'}
        description={
          target.active
            ? 'The user will no longer be able to sign in. You can reactivate the account later.'
            : 'The user will be able to sign in again.'
        }
        confirmLabel={target.active ? 'Deactivate' : 'Reactivate'}
        variant={target.active ? 'danger' : 'default'}
        loading={statusBusy}
        onConfirm={confirmStatusChange}
        onCancel={() => setStatusDialog(false)}
      />

      <ConfirmDialog
        open={deleteDialog}
        title="Delete this account?"
        description={
          <>
            This permanently removes <strong>{target.name}</strong> from the system. This action
            cannot be undone. Only inactive accounts can be deleted.
          </>
        }
        confirmLabel="Delete permanently"
        variant="danger"
        loading={deleteBusy}
        onConfirm={confirmDelete}
        onCancel={() => setDeleteDialog(false)}
      />

      <ConfirmDialog
        open={roleDialog !== null}
        title={
          roleDialog?.operation === 'add'
            ? `Add the ${roleDialog?.role} role?`
            : `Remove the ${roleDialog?.role} role?`
        }
        description={
          roleDialog?.operation === 'add'
            ? `This grants the ${roleDialog?.role} role to ${target.name}.`
            : `This removes the ${roleDialog?.role} role from ${target.name}. Backend rules protect against removing the last administrator and the last remaining role.`
        }
        confirmLabel={roleDialog?.operation === 'add' ? 'Add role' : 'Remove role'}
        variant={roleDialog?.operation === 'delete' ? 'danger' : 'default'}
        loading={roleBusy}
        onConfirm={confirmRoleChange}
        onCancel={() => setRoleDialog(null)}
      />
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

function BackLink() {
  return (
    <Link
      to="/app/users"
      className="inline-flex items-center gap-1.5 text-sm text-slate-500 hover:text-slate-700"
    >
      <ArrowLeft size={16} /> Back to directory
    </Link>
  );
}
