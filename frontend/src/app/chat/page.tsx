"use client";

import { SignedIn } from "@/features/auth/SignedIn";

export default function Chat() {
  return (
    <SignedIn role="user" loginPath="/login">
      {(user) => <p className="mt-6">Hello, {user.name}. The booking chat arrives in Phase 4.</p>}
    </SignedIn>
  );
}
