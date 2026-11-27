export type Role = 'admin' | 'support_agent' | 'user';

export type Permission =
  | 'view_own_profile'
  | 'update_own_profile'
  | 'view_all_users_profile'
  | 'update_user_info'
  | 'deactivate_users'
  | 'delete_users'
  | 'modify_user_roles';

export const ALL_PERMISSIONS: Permission[] = [
  'view_own_profile',
  'update_own_profile',
  'view_all_users_profile',
  'update_user_info',
  'deactivate_users',
  'delete_users',
  'modify_user_roles',
];

export const ALL_ROLES: Role[] = ['admin', 'support_agent', 'user'];

export interface AuthUser {
  id: number;
  name: string;
  age: number;
  email: string;
  active: boolean;
  roles: Role[];
  permissions: Permission[];
}

export interface User {
  id: number;
  name: string;
  age: number;
  email: string;
  active: boolean;
}

export interface UserWithRoles extends User {
  roles: Role[];
}

export interface RegistrationRequest {
  name: string;
  age: number;
  email: string;
  password: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface UpdateUserRequest {
  name: string;
  age: number;
}

export interface ChangeStatusRequest {
  id: number;
  status: 'deactivate' | 'reactivate';
}

export interface ModifyRoleRequest {
  id: number;
  role: Role;
  operation: 'add' | 'delete';
}

export interface UserRolesResponse {
  user_id: number;
  roles: Role[];
}

export interface ApiError {
  error: {
    code: string;
    message: string;
  };
}
