"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { api } from "@/lib/api";

type Field = { name: string; label: string; type: string; autoComplete: string };

type Props = { title: string; endpoint: string; redirectTo: string; fields: Field[] };

export function LoginForm({ title, endpoint, redirectTo, fields }: Props) {
  const router = useRouter();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      await api(endpoint, Object.fromEntries(new FormData(event.currentTarget)));
      router.push(redirectTo);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Sign in failed");
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto max-w-sm p-8">
      <h1 className="text-2xl font-semibold">CareQueue</h1>
      <p className="mt-1 text-slate-600">{title}</p>
      <form onSubmit={submit} className="mt-6 space-y-4">
        {fields.map((field) => (
          <label key={field.name} className="block text-sm font-medium">
            {field.label}
            <input
              name={field.name}
              type={field.type}
              autoComplete={field.autoComplete}
              required
              className="mt-1 w-full rounded border border-slate-300 bg-white px-3 py-2"
            />
          </label>
        ))}
        {error && (
          <p role="alert" className="text-sm text-red-700">
            {error}
          </p>
        )}
        <button
          disabled={busy}
          className="w-full rounded bg-teal-700 px-3 py-2 font-medium text-white disabled:opacity-50"
        >
          {busy ? "Signing in..." : "Sign in"}
        </button>
      </form>
    </main>
  );
}
