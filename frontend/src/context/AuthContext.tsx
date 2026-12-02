import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';
import type { AuthUser, Permission, Role, User, UserRolesResponse } from '@/types';
import { api, ApiClientError, installUnauthorizedHandler } from '@/services/api';
import {
  PLACEHOLDER_AUTH_USER,
  PLACEHOLDER_USER_ROLES_RESPONSES,
  PLACEHOLDER_USERS,
  hasPermission as hasPermissionUtil,
} from '@/services/placeholders';

// Toggle this to false once the FastAPI backend is connected. Until then the
// app uses isolated placeholder data so the entire UI can be exercised.
const USE_PLACEHOLDERS = false;

type InitState = 'loading' | 'unauthenticated' | 'error';

interface AuthContextValue {
  user: AuthUser | null;
  loading: boolean;
  initError: boolean;
  retryInit: () => void;
  register: (name: string, age: number, email: string, password: string) => Promise<void>;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  hasPermission: (perm: Permission) => boolean;
  // Placeholder-aware data accessors (no-op when USE_PLACEHOLDERS is false)
  listUsers: (active?: boolean) => Promise<User[]>;  
  getUserRoles: (id: number) => Promise<UserRolesResponse>;
  updateUserRolesCache: (id: number, roles: Role[]) => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [initState, setInitState] = useState<InitState>('loading');

  const loadSession = useCallback(async () => {
    if (USE_PLACEHOLDERS) {
      setUser(PLACEHOLDER_AUTH_USER);
      setInitState('unauthenticated');
      return;
    }
    setInitState('loading');
    try {
      const me = await api.getMe();
      setUser(me);
      setInitState('unauthenticated');
    } catch (err) {
      setUser(null);
      if (err instanceof ApiClientError && err.status === 401) {
        // No active session — show the normal login experience.
        setInitState('unauthenticated');
      } else {
        // Network or server failure — surface an initialisation error with a
        // retry option rather than silently treating the user as logged out.
        setInitState('error');
      }
    }
  }, []);

  useEffect(() => {
    void loadSession();
  }, [loadSession]);

  // Centralised 401 handler, installed into the API client so ANY
  // authenticated request that expires the session clears state and lets the
  // route guards redirect to /login. Public requests (login, registration)
  // are excluded inside the client so they never trigger this path.
  useEffect(() => {
    installUnauthorizedHandler(() => {
      setUser(null);
      setInitState('unauthenticated');
    });
  }, []);

  const register = useCallback(
    async (name: string, age: number, email: string, password: string) => {
      if (USE_PLACEHOLDERS) {
        // Simulate a successful registration without touching the network.
        return;
      }
      await api.register({ name, age, email, password });
    },
    [],
  );

  const login = useCallback(
    async (email: string, password: string) => {
      if (USE_PLACEHOLDERS) {
        // Simulate a successful session for any credentials in placeholder mode.
        setUser(PLACEHOLDER_AUTH_USER);
        return;
      }
      await api.login({ email, password });
      const me = await api.getMe();
      setUser(me);
    },
    [],
  );

  const logout = useCallback(async () => {
    if (!USE_PLACEHOLDERS) {
      try {
        await api.logout();
      } catch {
        // ignore network errors on logout — clear local state regardless
      }
    }
    setUser(null);
  }, []);

  const refreshUser = useCallback(async () => {
    if (USE_PLACEHOLDERS) {
      setUser(PLACEHOLDER_AUTH_USER);
      return;
    }
    try {
      const me = await api.getMe();
      setUser(me);
    } catch {
      setUser(null);
    }
  }, []);

  const hasPermission = useCallback(
    (perm: Permission) => hasPermissionUtil(user, perm),
    [user],
  );

  const listUsers = useCallback(async (active?: boolean): Promise<User[]> => {
    if (USE_PLACEHOLDERS) return PLACEHOLDER_USERS;
    return api.listUsers(active);
  }, []);

  const getUserRoles = useCallback(async (id: number): Promise<UserRolesResponse> => {
    if (USE_PLACEHOLDERS) {
      return (
        PLACEHOLDER_USER_ROLES_RESPONSES[id] ?? { user_id: id, roles: [] }
      );
    }
    return api.getUserRoles(id);
  }, []);

  const updateUserRolesCache = useCallback(
    (id: number, roles: Role[]) => {
      if (USE_PLACEHOLDERS) {
        PLACEHOLDER_USER_ROLES_RESPONSES[id] = { user_id: id, roles };
      }
      // In real mode, callers manage their own local state via getUserRoles.
    },
    [],
  );

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      loading: initState === 'loading',
      initError: initState === 'error',
      retryInit: () => void loadSession(),
      register,
      login,
      logout,
      refreshUser,
      hasPermission,
      listUsers,
      getUserRoles,
      updateUserRolesCache,
    }),
    [initState, user, register, login, logout, refreshUser, hasPermission, listUsers, getUserRoles, updateUserRolesCache, loadSession],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within an AuthProvider');
  return ctx;
}
