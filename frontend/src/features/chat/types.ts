export type Card = {
  id: string;
  action: "book" | "cancel";
  doctor: string;
  date: string;
  time: string;
  specialty?: string;
  fee?: string;
  token_number?: number;
};

export type Message = { role: "user" | "assistant" | "notice" | "error"; text: string };

export type ChatEvent =
  | { type: "text" | "notice" | "error"; text: string }
  | { type: "confirm"; card: Card }
  | { type: "done" };
