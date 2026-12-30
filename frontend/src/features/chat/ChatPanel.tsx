"use client";

import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import { useVoice } from "@/features/voice/useVoice";
import { VoicePanel } from "@/features/voice/VoicePanel";
import { ConfirmCard } from "./ConfirmCard";
import { MyBookings, useBookings } from "./MyBookings";
import type { Message } from "./types";
import { useChat } from "./useChat";

const STYLES: Record<Message["role"], string> = {
  user: "ml-auto bg-teal-700 text-white",
  assistant: "bg-white border border-slate-200",
  notice: "bg-teal-50 border border-teal-700 font-medium",
  error: "bg-red-50 text-red-800",
};

const EXAMPLES = ["Which doctors are available?", "What is my token number?"];

export function ChatPanel() {
  const { bookings, reload } = useBookings();
  const chat = useChat(reload);
  const reloadChat = chat.reload;
  const voice = useVoice(
    useCallback(() => {
      reloadChat();
      reload();
    }, [reloadChat, reload]),
  );
  const [text, setText] = useState("");
  const end = useRef<HTMLDivElement>(null);
  const blocked = chat.busy || chat.card !== null;

  useEffect(() => {
    end.current?.scrollIntoView({ block: "nearest" });
  }, [chat.messages, chat.card]);

  function submit(event: FormEvent) {
    event.preventDefault();
    if (text.trim() && !blocked) {
      chat.send(text.trim());
      setText("");
    }
  }

  return (
    <div className="mt-6 grid gap-6 md:grid-cols-[1fr_14rem]">
      <section aria-label="Chat" className="flex h-[75vh] flex-col">
        <div aria-live="polite" className="min-h-24 flex-1 space-y-2 overflow-y-auto pr-1">
          {chat.messages.length === 0 && !chat.busy && (
            <div className="flex flex-wrap gap-2">
              {EXAMPLES.map((example) => (
                <button key={example} onClick={() => chat.send(example)} className="rounded-full border border-teal-700 px-3 py-1 text-sm text-teal-700">
                  {example}
                </button>
              ))}
            </div>
          )}
          {chat.messages.map((message, index) => (
            <p key={index} className={`w-fit max-w-[85%] whitespace-pre-wrap rounded px-3 py-2 text-sm ${STYLES[message.role]}`}>
              {message.text}
            </p>
          ))}
          {chat.card && (
            <ConfirmCard
              card={chat.card}
              onAnswer={(approved) =>
                voice.connected ? chat.answerInCall((id) => voice.answer(id, approved)) : chat.answer(approved)
              }
            />
          )}
          {chat.busy && <p className="text-sm text-slate-500">Working...</p>}
          <div ref={end} />
        </div>
        <VoicePanel voice={voice} />
        <form onSubmit={submit} className="mt-3 flex gap-2">
          <input
            value={text}
            onChange={(event) => setText(event.target.value)}
            maxLength={500}
            aria-label="Message"
            placeholder={chat.card ? "Press Confirm or No above" : "Ask about doctors, booking or your token"}
            className="flex-1 rounded border border-slate-300 bg-white px-3 py-2 text-sm"
          />
          <button disabled={blocked} className="rounded bg-teal-700 px-4 py-2 text-sm font-medium text-white disabled:opacity-50">
            Send
          </button>
        </form>
        <button onClick={chat.newChat} disabled={chat.busy} className="mt-2 self-start text-sm text-teal-700 underline">
          New chat
        </button>
      </section>
      <MyBookings bookings={bookings} />
    </div>
  );
}
