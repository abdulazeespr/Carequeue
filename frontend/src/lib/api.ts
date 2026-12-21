export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

const FAILED = "Something went wrong. Please try again.";

/** fetch with messages a patient can understand. */
export async function request(path: string, init: RequestInit): Promise<Response> {
  const response = await fetch(`/api${path}`, init).catch(() => {
    throw new ApiError(0, "Could not reach the server. Check your connection and try again.");
  });
  if (!response.ok) {
    const detail = (await response.json().catch(() => null))?.detail;
    const fallback = response.status >= 500 ? FAILED : "Please check what you entered";
    throw new ApiError(response.status, typeof detail === "string" ? detail : fallback);
  }
  return response;
}

export async function api<T>(path: string, body?: unknown, method?: string): Promise<T> {
  const response = await request(path, {
    method: method ?? (body === undefined ? "GET" : "POST"),
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
    cache: "no-store",
  });
  return response.status === 204 ? (undefined as T) : response.json();
}
