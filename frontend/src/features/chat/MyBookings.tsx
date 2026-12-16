"use client";

import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";

type Booking = {
  id: number;
  token_number: number;
  status: string;
  doctor_name: string;
  date: string;
  start_time: string;
};

export function useBookings() {
  const [bookings, setBookings] = useState<Booking[]>([]);
  const reload = useCallback(() => {
    api<Booking[]>("/me/appointments")
      .then(setBookings)
      .catch(() => {});
  }, []);
  useEffect(reload, [reload]);
  return { bookings, reload };
}

export function MyBookings({ bookings }: { bookings: Booking[] }) {
  return (
    <aside className="text-sm">
      <h2 className="font-semibold">My bookings</h2>
      {bookings.length === 0 && <p className="mt-2 text-slate-600">No bookings yet.</p>}
      <ul className="mt-2 space-y-2">
        {bookings.map((booking) => (
          <li key={booking.id} className="rounded border border-slate-200 bg-white p-3">
            <p className="text-lg font-semibold">Token {booking.token_number}</p>
            <p>{booking.doctor_name}</p>
            <p>
              {booking.date}, {booking.start_time.slice(0, 5)}
            </p>
            <p className="text-slate-600">{booking.status}</p>
          </li>
        ))}
      </ul>
    </aside>
  );
}
