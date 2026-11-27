import type { AuthUser, Permission, Role, User, UserRolesResponse } from '@/types';

// -----------------------------------------------------------------------------
// PLACEHOLDER DATA
//
// This file is the ONLY source of placeholder/demo data in the application.
// It exists purely so the UI can be exercised before the FastAPI backend is
// connected. None of these values are wired into the API service layer
// (services/api.ts) — the api client always talks to VITE_API_BASE_URL.
//
// When the backend is ready, delete this file and remove its single import
// from the AuthContext. The rest of the app requires no changes.
// -----------------------------------------------------------------------------

export const PLACEHOLDER_AUTH_USER: AuthUser = {
  id: 27,
  name: 'Example Admin',
  age: 34,
  email: 'admin@example.com',
  active: true,
  roles: ['admin'],
  permissions: [
    'view_own_profile',
    'update_own_profile',
    'view_all_users_profile',
    'update_user_info',
    'deactivate_users',
    'delete_users',
    'modify_user_roles',
  ],
};

export const PLACEHOLDER_USERS: User[] = [
  { id: 27, name: 'Example Admin', age: 34, email: 'admin@example.com', active: true },
  { id: 28, name: 'Sarah Chen', age: 29, email: 'sarah.chen@example.com', active: true },
  { id: 29, name: 'Marcus Webb', age: 41, email: 'marcus.webb@example.com', active: true },
  { id: 30, name: 'Priya Nair', age: 26, email: 'priya.nair@example.com', active: false },
  { id: 31, name: 'Diego Alvarez', age: 38, email: 'diego.alvarez@example.com', active: true },
  { id: 32, name: 'Lena Fischer', age: 23, email: 'lena.fischer@example.com', active: false },
];

export const PLACEHOLDER_USER_ROLES: Record<number, Role[]> = {
  27: ['admin'],
  28: ['support_agent'],
  29: ['user'],
  30: ['user'],
  31: ['support_agent', 'user'],
  32: [],
};

export const PLACEHOLDER_USER_ROLES_RESPONSES: Record<number, UserRolesResponse> = Object.fromEntries(
  Object.entries(PLACEHOLDER_USER_ROLES).map(([id, roles]) => [
    id,
    { user_id: Number(id), roles },
  ]),
);

// Utility for guarded permission checks (kept here so the UI stays usable in
// placeholder mode; the same logic is used by the real auth context).
export function hasPermission(user: AuthUser | null, perm: Permission): boolean {
  return Boolean(user?.permissions.includes(perm));
}

export function hasAnyPermission(user: AuthUser | null, perms: Permission[]): boolean {
  return perms.some((p) => hasPermission(user, p));
}

export function hasRole(user: AuthUser | null, role: Role): boolean {
  return Boolean(user?.roles.includes(role));
}
