"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";
import { api } from "@/lib/api";
import type { Role, User } from "./types";

type Props = { role: Role; loginPath: string; children: (user: User) => ReactNode };

/** Shows the page only to a signed-in user with the given role. The API enforces the same. */
export function SignedIn({ role, loginPath, children }: Props) {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    api<User>("/auth/me")
      .then((me) => (me.role === role ? setUser(me) : router.replace(loginPath)))
      .catch(() => router.replace(loginPath));
  }, [role, loginPath, router]);

  async function signOut() {
    await api("/auth/logout", undefined, "POST");
    router.replace(loginPath);
  }

  if (!user) return <p className="p-8 text-slate-600">Loading...</p>;

  return (
    <main className="mx-auto max-w-4xl p-8">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">CareQueue</h1>
        <button onClick={signOut} className="text-sm text-teal-700 underline">
          Sign out
        </button>
      </header>
      {children(user)}
    </main>
  );
}
