import type {
  AuthUser,
  ChangeStatusRequest,
  LoginRequest,
  ModifyRoleRequest,
  RegistrationRequest,
  UpdateUserRequest,
  User,
  UserRolesResponse,
} from '@/types';

const BASE_URL = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? '';
const API_PREFIX = '/users';

class ApiClientError extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string, message: string) {
    super(message);
    this.name = 'ApiClientError';
    this.status = status;
    this.code = code;
  }
}

export { ApiClientError };

interface RequestOptions {
  method?: string;
  body?: unknown;
  signal?: AbortSignal;
}

// Centralised 401 handler, installed by AuthContext. When an authenticated
// request returns 401 the user is cleared and routed to /login. Set to a
// no-op until installed so module-level code is safe.
let onUnauthorized: () => void = () => {};

export function installUnauthorizedHandler(handler: () => void): void {
  onUnauthorized = handler;
}

// Requests that are part of the public auth flow (login, registration) must
// not be treated as expired authenticated sessions: a 401 there is a normal
// "bad credentials" result, not a session expiry.
const PUBLIC_PATHS = new Set(['/', '/auth/login']);

async function request<T>(path: string, opts: RequestOptions = {}): Promise<T> {
  const { method = 'GET', body, signal } = opts;
  const headers: Record<string, string> = { Accept: 'application/json' };
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
  }

  let response: Response;
  try {
    response = await fetch(`${BASE_URL}${API_PREFIX}${path}`, {
      method,
      headers,
      credentials: 'include',
      body: body !== undefined ? JSON.stringify(body) : undefined,
      signal,
    });
  } catch {
    throw new ApiClientError(0, 'NETWORK_ERROR', 'Unable to reach the server. Check your connection and try again.');
  }

  if (response.status === 204) {
    return undefined as T;
  }

  // Parse the body safely: the server may return an empty body or non-JSON
  // content (e.g. an HTML error page from an intermediary). Never let a
  // JSON.parse failure mask the real HTTP status.
  const text = await response.text();
  let data: unknown = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = null;
    }
  }

  if (!response.ok) {
    const errBody = (data as { error?: { code?: string; message?: string } } | null)?.error;
    const message =
      typeof errBody?.message === 'string'
        ? errBody.message
        : `Request failed with status ${response.status}`;
    const code = typeof errBody?.code === 'string' ? errBody.code : `HTTP_${response.status}`;
    const error = new ApiClientError(response.status, code, message);

    // Centralised session-expiry handling for authenticated requests only.
    if (response.status === 401 && !PUBLIC_PATHS.has(path)) {
      onUnauthorized();
    }

    throw error;
  }

  return data as T;
}

export const api = {
  register: (payload: RegistrationRequest) => request<User>('/', { method: 'POST', body: payload }),
  login: (payload: LoginRequest) =>
    request<{ message?: string }>('/auth/login', { method: 'POST', body: payload }),
  logout: () => request<{ message?: string }>('/auth/logout', { method: 'POST' }),
  getMe: () => request<AuthUser>('/auth/me', { method: 'GET' }),
listUsers: (active?: boolean) => request<User[]>(active === undefined ? '/' : `/?active=${active}`, { method: 'GET' }),  
  getUser: (id: number) => request<User>(`/${id}`, { method: 'GET' }),
  updateUser: (id: number, payload: UpdateUserRequest) =>
    request<User>(`/${id}`, { method: 'PUT', body: payload }),
  changeStatus: (payload: ChangeStatusRequest) =>
    request<User>('/change-status', { method: 'PATCH', body: payload }),
  modifyRole: (payload: ModifyRoleRequest) =>
    request<{ message?: string }>('/admin/modifyuserrole', { method: 'PATCH', body: payload }),
  deleteUser: (id: number) => request<void>(`/${id}`, { method: 'DELETE' }),
  getUserRoles: (id: number) => request<UserRolesResponse>(`/${id}/roles`, { method: 'GET' }),
};
