import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from '@/context/AuthContext';
import { ToastProvider } from '@/context/ToastContext';
import { PublicOnly } from '@/components/PublicOnly';
import { RequireAuth } from '@/components/RequireAuth';
import { AppLayout } from '@/components/layouts/AppLayout';
import { RegistrationPage } from '@/pages/RegistrationPage';
import { LoginPage } from '@/pages/LoginPage';
import { HomePage } from '@/pages/HomePage';
import { ProfilePage } from '@/pages/ProfilePage';
import { UserDirectoryPage } from '@/pages/UserDirectoryPage';
import { UserDetailsPage } from '@/pages/UserDetailsPage';
import { NotFoundPage } from '@/pages/NotFoundPage';

function App() {
  return (
    <BrowserRouter>
      <ToastProvider>
        <AuthProvider>
          <Routes>
            <Route path="/" element={<Navigate to="/app" replace />} />

            {/* Public */}
            <Route
              path="/register"
              element={
                <PublicOnly>
                  <RegistrationPage />
                </PublicOnly>
              }
            />
            <Route
              path="/login"
              element={
                <PublicOnly>
                  <LoginPage />
                </PublicOnly>
              }
            />

            {/* Authenticated app */}
            <Route
              path="/app"
              element={
                <RequireAuth>
                  <AppLayout />
                </RequireAuth>
              }
            >
              <Route index element={<HomePage />} />
              <Route
                path="profile"
                element={
                  <RequireAuth permission="view_own_profile">
                    <ProfilePage />
                  </RequireAuth>
                }
              />
              <Route
                path="users"
                element={
                  <RequireAuth permission="view_all_users_profile">
                    <UserDirectoryPage />
                  </RequireAuth>
                }
              />
              <Route
                path="users/:id"
                element={
                  <RequireAuth permission="view_all_users_profile">
                    <UserDetailsPage />
                  </RequireAuth>
                }
              />
            </Route>

            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </AuthProvider>
      </ToastProvider>
    </BrowserRouter>
  );
}

export default App;
