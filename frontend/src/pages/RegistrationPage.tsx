import { useState, type FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { CheckCircle2 } from 'lucide-react';
import { AuthLayout, AuthLink } from '@/components/layouts/AuthLayout';
import { PasswordField, TextField } from '@/components/ui/Field';
import { Button } from '@/components/ui/Button';
import { ApiClientError } from '@/services/api';
import { isStatus } from '@/lib/errors';
import { useToast } from '@/context/ToastContext';
import { useAuth } from '@/context/AuthContext';

interface FormState {
  name: string;
  age: string;
  email: string;
  password: string;
}

interface FieldErrors {
  name?: string;
  age?: string;
  email?: string;
  password?: string;
}

const INITIAL: FormState = { name: '', age: '', email: '', password: '' };

function validate(values: FormState): FieldErrors {
  const errs: FieldErrors = {};
  if (!values.name.trim()) errs.name = 'Name is required.';
  if (!values.age) {
    errs.age = 'Age is required.';
  } else {
    const n = Number(values.age);
    if (!Number.isInteger(n)) errs.age = 'Age must be a whole number.';
    else if (n < 13) errs.age = 'You must be at least 13 years old.';
    else if (n > 120) errs.age = 'Please enter a valid age.';
  }
  if (!values.email.trim()) {
    errs.email = 'Email is required.';
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(values.email)) {
    errs.email = 'Enter a valid email address.';
  }
  if (!values.password) {
    errs.password = 'Password is required.';
  } else if (values.password.length < 8) {
    errs.password = 'Password must be at least 8 characters.';
  }
  return errs;
}

export function RegistrationPage() {
  const navigate = useNavigate();
  const toast = useToast();
  const { register } = useAuth();
  const [values, setValues] = useState<FormState>(INITIAL);
  const [errors, setErrors] = useState<FieldErrors>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [success, setSuccess] = useState(false);

  const update = (field: keyof FormState, value: string) => {
    setValues((v) => ({ ...v, [field]: value }));
    setErrors((e) => ({ ...e, [field]: undefined }));
    setFormError(null);
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    const validation = validate(values);
    setErrors(validation);
    if (Object.keys(validation).length > 0) return;

    setSubmitting(true);
    setFormError(null);
    try {
      await register(
        values.name.trim(),
        Number(values.age),
        values.email.trim(),
        values.password,
      );
      setSuccess(true);
      toast.push('success', 'Account created. You can now sign in.');
    } catch (err) {
      if (isStatus(err, 409)) {
        setFormError('An account with this email already exists.');
      } else if (isStatus(err, 422)) {
        setFormError(err instanceof ApiClientError ? err.message : 'Some details were invalid.');
      } else if (err instanceof ApiClientError && err.status === 0) {
        setFormError(err.message);
      } else {
        setFormError(err instanceof ApiClientError ? err.message : 'Registration failed. Please try again.');
      }
    } finally {
      setSubmitting(false);
    }
  };

  if (success) {
    return (
      <AuthLayout title="Account created" subtitle="Your registration was successful.">
        <div className="card p-6 text-center">
          <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-emerald-50 text-emerald-600">
            <CheckCircle2 size={24} />
          </div>
          <h2 className="text-base font-semibold text-slate-900">Welcome aboard, {values.name.split(' ')[0]}.</h2>
          <p className="mt-2 text-sm text-slate-500">
            Your account has been created with the default user role. You can now sign in to continue.
          </p>
          <Button className="mt-6 w-full" onClick={() => navigate('/login')}>
            Continue to sign in
          </Button>
          <p className="mt-4 text-sm text-slate-500">
            Lost? <AuthLink to="/login">Go to login</AuthLink>
          </p>
        </div>
      </AuthLayout>
    );
  }

  return (
    <AuthLayout
      title="Create your account"
      subtitle="Register to access the user management console."
      footer={
        <>
          Already have an account? <AuthLink to="/login">Sign in</AuthLink>
        </>
      }
    >
      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {formError && (
          <div className="rounded-lg border border-red-200 bg-red-50 px-3.5 py-2.5 text-sm text-red-700">
            {formError}
          </div>
        )}
        <TextField
          label="Name"
          name="name"
          autoComplete="name"
          value={values.name}
          onChange={(e) => update('name', e.target.value)}
          placeholder="Jane Doe"
          error={errors.name}
        />
        <TextField
          label="Age"
          name="age"
          type="number"
          inputMode="numeric"
          min={13}
          max={120}
          value={values.age}
          onChange={(e) => update('age', e.target.value)}
          placeholder="30"
          error={errors.age}
        />
        <TextField
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          value={values.email}
          onChange={(e) => update('email', e.target.value)}
          placeholder="you@example.com"
          error={errors.email}
        />
        <PasswordField
          label="Password"
          name="password"
          autoComplete="new-password"
          value={values.password}
          onChange={(e) => update('password', e.target.value)}
          placeholder="At least 8 characters"
          error={errors.password}
          hint="Use at least 8 characters."
        />
        <Button type="submit" loading={submitting} className="w-full">
          Create account
        </Button>
        <p className="text-center text-xs text-slate-400">
          Your account is created with the default user role. You cannot choose a role during registration.
        </p>
      </form>
    </AuthLayout>
  );
}


