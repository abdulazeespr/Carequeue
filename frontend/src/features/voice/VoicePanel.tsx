import { useEffect, useRef, useState } from "react";
import { useVoice, type Status } from "./useVoice";

const LABELS: Record<Exclude<Status, "off">, string> = {
  connecting: "Connecting...",
  listening: "Listening",
  thinking: "Thinking...",
  speaking: "Speaking",
};

const MAIN = "rounded bg-teal-700 px-4 py-1 font-medium text-white";
const PLAIN = "rounded border border-slate-300 px-4 py-1";

export function VoicePanel({ onEnd }: { onEnd: () => void }) {
  const voice = useVoice(onEnd);
  const [asking, setAsking] = useState(false);
  const captions = useRef<HTMLDivElement>(null);
  const inCall = voice.status !== "off";

  useEffect(() => {
    captions.current?.scrollTo({ top: captions.current.scrollHeight });
  }, [voice.lines]);

  if (!inCall && !asking && !voice.error && voice.lines.length === 0) {
    return (
      <button onClick={() => setAsking(true)} className="mt-3 self-start rounded border border-teal-700 px-4 py-2 text-sm font-medium text-teal-700">
        Talk to the assistant
      </button>
    );
  }

  return (
    <div role="group" aria-label="Voice assistant" className="mt-3 rounded border border-teal-700 bg-white p-4 text-sm">
      {voice.lines.length > 0 && (
        <div ref={captions} className="mb-3 max-h-40 space-y-1 overflow-y-auto">
          {voice.lines.map((line) => (
            <p key={line.id}>
              <span className="font-semibold">{line.who === "patient" ? "You" : "Assistant"}: </span>
              {line.text}
            </p>
          ))}
        </div>
      )}

      {inCall ? (
        <div className="flex flex-wrap items-center gap-2">
          <p role="status" className="mr-auto font-medium text-teal-700">
            {voice.muted && voice.status === "listening" ? "Muted" : LABELS[voice.status as Exclude<Status, "off">]}
          </p>
          {voice.status !== "connecting" && (
            <button onClick={voice.toggleMute} aria-pressed={voice.muted} className={PLAIN}>
              {voice.muted ? "Unmute" : "Mute"}
            </button>
          )}
          <button onClick={voice.end} className="rounded bg-red-700 px-4 py-1 font-medium text-white">
            End call
          </button>
        </div>
      ) : (
        <>
          {voice.error && (
            <p role="alert" className="mb-2 text-red-800">
              {voice.error}
            </p>
          )}
          <p className="text-slate-600">
            Your voice is sent to LiveKit and its speech and AI providers to work out what you said.
            CareQueue does not record it. This is a demo: use made-up details only.
          </p>
          <div className="mt-3 flex gap-2">
            <button
              onClick={() => {
                setAsking(true);
                voice.start();
              }}
              className={MAIN}
            >
              Start call
            </button>
            {voice.lines.length === 0 && !voice.error && (
              <button onClick={() => setAsking(false)} className={PLAIN}>
                Not now
              </button>
            )}
          </div>
        </>
      )}
    </div>
  );
}
