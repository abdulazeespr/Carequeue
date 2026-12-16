"use client";

import { SignedIn } from "@/features/auth/SignedIn";

export default function Admin() {
  return (
    <SignedIn role="admin" loginPath="/admin/login">
      {(user) => (
        <p className="mt-6">Signed in as {user.name} (admin). Doctors and schedules arrive in Phase 2.</p>
      )}
    </SignedIn>
  );
}
