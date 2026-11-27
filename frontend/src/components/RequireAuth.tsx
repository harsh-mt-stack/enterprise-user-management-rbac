import type { ReactNode } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '@/context/AuthContext';
import { Spinner, ErrorState } from '@/components/ui';
import type { Permission } from '@/types';

interface RequireAuthProps {
  children: ReactNode;
  permission?: Permission;
}

export function RequireAuth({ children, permission }: RequireAuthProps) {
  const { user, loading, initError, retryInit, hasPermission } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <Spinner size={28} />
      </div>
    );
  }

  if (initError) {
    return (
      <div className="flex min-h-screen items-center justify-center px-6">
        <div className="w-full max-w-md">
          <ErrorState
            message="We couldn't reach the server to start your session. Check your connection and try again."
            onRetry={retryInit}
          />
        </div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  if (permission && !hasPermission(permission)) {
    return <Navigate to="/app" replace />;
  }

  return <>{children}</>;
}
