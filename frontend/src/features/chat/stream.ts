import { request } from "@/lib/api";
import type { ChatEvent } from "./types";

/** POSTs and reads the server-sent events of the reply. */
export async function postStream(path: string, body: unknown, onEvent: (event: ChatEvent) => void) {
  const response = await request(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const reader = response.body!.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  let finished = false;
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += value;
    const parts = buffer.split("\n\n");
    buffer = parts.pop() ?? "";
    for (const part of parts) {
      if (!part.startsWith("data: ")) continue;
      const event: ChatEvent = JSON.parse(part.slice(6));
      if (event.type === "done") finished = true;
      onEvent(event);
    }
  }
  if (!finished) throw new Error("The reply was cut off. Please reload the page.");
}
