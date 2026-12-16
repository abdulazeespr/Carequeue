import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";

/** Loads a list, and runs changes that reload it and report errors. */
export function useData<T>(path: string) {
  const [items, setItems] = useState<T[]>([]);
  const [error, setError] = useState("");

  const reload = useCallback(
    () =>
      api<T[]>(path)
        .then(setItems)
        .catch((cause: Error) => setError(cause.message)),
    [path],
  );

  useEffect(() => {
    reload();
  }, [reload]);

  async function change(url: string, body: unknown, method: "POST" | "PATCH") {
    setError("");
    try {
      await api(url, body, method);
      await reload();
      return true;
    } catch (cause) {
      setError((cause as Error).message);
      return false;
    }
  }

  return { items, error, change, reload };
}
