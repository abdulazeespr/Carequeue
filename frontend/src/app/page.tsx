"use client";

import { useEffect, useState } from "react";
import { getHealth } from "@/lib/api";

export default function Home() {
  const [status, setStatus] = useState("checking...");

  useEffect(() => {
    getHealth()
      .then((health) => setStatus(`API ${health.status}, database ${health.database}`))
      .catch(() => setStatus("API not reachable"));
  }, []);

  return (
    <main className="mx-auto max-w-md p-8">
      <h1 className="text-2xl font-semibold">CareQueue</h1>
      <p className="mt-2 text-slate-600">{status}</p>
    </main>
  );
}
