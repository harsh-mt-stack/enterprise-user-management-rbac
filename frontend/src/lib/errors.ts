import { ApiClientError } from '@/services/api';

export function friendlyError(err: unknown): string {
  if (err instanceof ApiClientError) {
    return err.message;
  }
  if (err instanceof Error) return err.message;
  return 'Something went wrong. Please try again.';
}

export function isStatus(err: unknown, status: number): boolean {
  return err instanceof ApiClientError && err.status === status;
}
