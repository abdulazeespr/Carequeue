import { useCallback, useEffect, useRef, useState } from "react";
import type { LocalAudioTrack, Room } from "livekit-client";
import { api, ApiError } from "@/lib/api";

export type Status = "off" | "connecting" | "listening" | "thinking" | "speaking";
export type Line = { id: string; who: "patient" | "assistant"; text: string };

type Call = {
  room?: Room;
  mic?: LocalAudioTrack;
  audio?: HTMLMediaElement;
  timer?: ReturnType<typeof setTimeout>;
};

// A sleeping worker can take 10 to 20 seconds to join.
const ANSWER_WITHIN_MS = 30_000;
const NO_ANSWER = "The voice assistant did not answer. Please try again, or type your message.";
const CUT_OFF = "The call ended. Please start again, or type your message.";

function explain(cause: unknown): string {
  if (cause instanceof ApiError) return cause.message;
  const name = (cause as Error)?.name;
  if (name === "NotAllowedError") return "The microphone is blocked. Allow it in your browser and try again.";
  if (name === "NotFoundError") return "No microphone was found.";
  return "Could not start the call. Please try again, or type your message.";
}

/** One voice call: microphone, LiveKit room, assistant audio and live captions. */
export function useVoice(onChatChanged: () => void) {
  const [status, setStatus] = useState<Status>("off");
  const [muted, setMuted] = useState(false);
  const [lines, setLines] = useState<Line[]>([]);
  const [error, setError] = useState("");
  // The call in progress. Work belonging to any other call is ignored.
  const current = useRef<Call | null>(null);

  const end = useCallback((message = "") => {
    const call = current.current;
    if (!call) return;
    current.current = null;
    clearTimeout(call.timer);
    call.mic?.stop();
    call.audio?.remove();
    call.room?.disconnect();
    setStatus("off");
    setMuted(false);
    setError(message);
    onChatChanged();
  }, [onChatChanged]);

  useEffect(() => () => end(), [end]);

  async function start() {
    if (current.current) return;
    const call: Call = {};
    current.current = call;
    const active = () => current.current === call;
    setStatus("connecting");
    setLines([]);
    setError("");

    try {
      const { createLocalAudioTrack, Room, RoomEvent, Track } = await import("livekit-client");
      // Ask for the microphone first, so a refusal does not use up a call.
      const mic = await createLocalAudioTrack({ echoCancellation: true, noiseSuppression: true });
      if (!active()) return mic.stop();
      call.mic = mic;

      const { url, token } = await api<{ url: string; token: string }>("/voice/token", undefined, "POST");
      if (!active()) return;

      const room = new Room();
      call.room = room;
      room
        .on(RoomEvent.TrackSubscribed, (track) => {
          if (!active() || track.kind !== Track.Kind.Audio) return;
          call.audio?.remove();
          call.audio = document.body.appendChild(track.attach());
        })
        .on(RoomEvent.ParticipantAttributesChanged, (changed, participant) => {
          const state = changed["lk.agent.state"];
          if (!active() || participant.isLocal) return;
          if (state === "listening" || state === "thinking" || state === "speaking") {
            clearTimeout(call.timer);
            setStatus(state);
          }
        })
        .on(RoomEvent.ParticipantDisconnected, () => active() && end(CUT_OFF))
        .on(RoomEvent.Disconnected, () => active() && end(CUT_OFF));

      // Each segment is one thing said. Later streams with the same id replace the text.
      room.registerTextStreamHandler("lk.transcription", async (reader, { identity }) => {
        const id = reader.info.attributes?.["lk.segment_id"] ?? reader.info.id;
        const who = identity === room.localParticipant.identity ? "patient" : "assistant";
        let text = "";
        try {
          for await (const part of reader) {
            text += part;
            if (!active()) return;
            const line: Line = { id, who, text };
            setLines((all) =>
              all.some((l) => l.id === id) ? all.map((l) => (l.id === id ? line : l)) : [...all, line],
            );
          }
        } catch {
          // The call ended in the middle of a caption.
        }
      });

      // The card and messages come from the server, as in typed chat.
      room.registerTextStreamHandler("carequeue.chat-changed", async (reader) => {
        await reader.readAll();
        if (active()) onChatChanged();
      });

      call.timer = setTimeout(() => active() && end(NO_ANSWER), ANSWER_WITHIN_MS);
      await room.connect(url, token);
      if (!active()) return void room.disconnect();
      await room.localParticipant.publishTrack(mic);
    } catch (cause) {
      if (active()) end(explain(cause));
    }
  }

  async function toggleMute() {
    const mic = current.current?.mic;
    if (!mic) return;
    await (muted ? mic.unmute() : mic.mute());
    setMuted(!muted);
  }

  /** A tap on the confirm card. The assistant says the result. */
  async function answer(id: string, approved: boolean) {
    const room = current.current?.room;
    const assistant = room && [...room.remoteParticipants.keys()][0];
    if (!assistant) throw new Error("The call has ended. Please press the button again.");
    await room.localParticipant.performRpc({
      destinationIdentity: assistant,
      method: "carequeue.confirm",
      payload: JSON.stringify({ id, approved }),
    });
  }

  const connected = status !== "off" && status !== "connecting";
  return { status, connected, muted, lines, error, start, end: () => end(), toggleMute, answer };
}
