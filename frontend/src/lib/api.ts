export type Health = { status: "ok" | "degraded"; database: "up" | "down" };

export async function getHealth(): Promise<Health> {
  const response = await fetch("/api/health", { cache: "no-store" });
  // 503 still carries a health body.
  if (!response.ok && response.status !== 503) {
    throw new Error(`Health check failed: ${response.status}`);
  }
  return response.json();
}
