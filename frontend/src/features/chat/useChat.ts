import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";
import { postStream } from "./stream";
import type { Card, ChatEvent, Message } from "./types";

type History = { messages: Message[]; confirm: Card | null };

export function useChat(onBookingsChanged: () => void) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [card, setCard] = useState<Card | null>(null);
  const [busy, setBusy] = useState(true);

  const load = useCallback(async () => {
    try {
      const history = await api<History>("/chat/history");
      setMessages(history.messages);
      setCard(history.confirm);
    } catch (cause) {
      setMessages([{ role: "error", text: (cause as Error).message }]);
    }
    setBusy(false);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function run(path: string, body: unknown) {
    setBusy(true);
    setCard(null);
    let replying = false;
    const add = (message: Message) => setMessages((all) => [...all, message]);

    function onEvent(event: ChatEvent) {
      if (event.type === "text") {
        if (!replying) {
          replying = true;
          add({ role: "assistant", text: event.text });
        } else {
          setMessages((all) => {
            const last = all[all.length - 1];
            return [...all.slice(0, -1), { ...last, text: last.text + event.text }];
          });
        }
        return;
      }
      replying = false;
      if (event.type === "confirm") setCard(event.card);
      else if (event.type === "notice") {
        add({ role: "notice", text: event.text });
        onBookingsChanged();
      } else if (event.type === "error") add({ role: "error", text: event.text });
    }

    try {
      await postStream(path, body, onEvent);
    } catch (cause) {
      // Show what the server really holds, so a waiting confirm card is not lost.
      await load();
      add({ role: "error", text: (cause as Error).message });
    }
    setBusy(false);
    onBookingsChanged();
  }

  return {
    messages,
    card,
    busy,
    reload: load,
    /** A tap on the card during a voice call: the call delivers it, not `/chat/confirm`. */
    async answerInCall(deliver: (id: string) => Promise<void>) {
      if (!card) return;
      setCard(null); // no second tap
      try {
        await deliver(card.id);
      } catch (cause) {
        await load();
        setMessages((all) => [...all, { role: "error", text: (cause as Error).message }]);
      }
    },
    send(text: string) {
      setMessages((all) => [...all, { role: "user", text }]);
      return run("/chat", { message: text });
    },
    answer(approved: boolean) {
      return card && run("/chat/confirm", { id: card.id, approved });
    },
    async newChat() {
      try {
        await api("/chat/new", undefined, "POST");
        await load();
      } catch (cause) {
        setMessages((all) => [...all, { role: "error", text: (cause as Error).message }]);
      }
    },
  };
}
