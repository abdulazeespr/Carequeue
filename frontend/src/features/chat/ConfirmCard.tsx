import type { Card } from "./types";

export function ConfirmCard({ card, onAnswer }: { card: Card; onAnswer: (approved: boolean) => void }) {
  const booking = card.action === "book";
  return (
    <div role="group" aria-label="Please confirm" className="rounded border border-teal-700 bg-white p-4 text-sm">
      <p className="font-semibold">{booking ? "Book this appointment?" : "Cancel this booking?"}</p>
      <p className="mt-1">
        {card.doctor}
        {card.specialty && ` (${card.specialty})`}
      </p>
      <p>
        {card.date}, {card.time}
      </p>
      {card.fee && <p>Fee: Rs {card.fee}, paid at the hospital</p>}
      {card.token_number && <p>Token {card.token_number}</p>}
      <div className="mt-3 flex gap-2">
        <button onClick={() => onAnswer(true)} className="rounded bg-teal-700 px-4 py-1 font-medium text-white">
          Confirm
        </button>
        <button onClick={() => onAnswer(false)} className="rounded border border-slate-300 px-4 py-1">
          No
        </button>
      </div>
    </div>
  );
}
