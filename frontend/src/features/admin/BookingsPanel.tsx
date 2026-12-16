"use client";

import { useState } from "react";
import { shortTime, type Appointment, type Doctor, type DoctorSession } from "./types";
import { ConfirmButton, ErrorText, Table, input, link } from "./ui";
import { useData } from "./useData";

export function BookingsPanel() {
  const [date, setDate] = useState("");
  const [doctorId, setDoctorId] = useState("");
  const query = new URLSearchParams();
  if (date) query.set("date", date);
  if (doctorId) query.set("doctor_id", doctorId);

  const doctors = useData<Doctor>("/admin/doctors");
  const sessions = useData<DoctorSession>("/admin/sessions");
  const appointments = useData<Appointment>(`/admin/appointments?${query}`);

  async function setSession(session: DoctorSession, status: DoctorSession["status"]) {
    if (await sessions.change(`/admin/sessions/${session.id}`, { status }, "PATCH")) {
      // Cancelling a date also cancels its bookings, so reload them.
      await appointments.reload();
    }
  }

  return (
    <>
      <section className="mt-6">
        <h2 className="text-lg font-semibold">Upcoming dates</h2>
        <ErrorText>{sessions.error}</ErrorText>
        <Table head={["Date", "Time", "Doctor", "Tokens given", "Status", ""]}>
          {sessions.items.map((session) => (
            <tr key={session.id}>
              <td>{session.date}</td>
              <td>
                {shortTime(session.start_time)} to {shortTime(session.end_time)}
              </td>
              <td>{session.doctor_name}</td>
              <td>
                {session.last_token} of {session.max_tokens}
              </td>
              <td>{session.status === "open" ? "Open" : "Cancelled"}</td>
              <td>
                {session.status === "open" ? (
                  <ConfirmButton label="Cancel date" onConfirm={() => setSession(session, "cancelled")} />
                ) : (
                  <button className={link} onClick={() => setSession(session, "open")}>
                    Reopen
                  </button>
                )}
              </td>
            </tr>
          ))}
        </Table>
      </section>
      <section className="mt-8">
        <h2 className="text-lg font-semibold">Bookings</h2>
        <div className="mt-2 flex flex-wrap gap-2">
          <input type="date" aria-label="Filter by date" value={date} onChange={(e) => setDate(e.target.value)} className={input} />
          <select aria-label="Filter by doctor" value={doctorId} onChange={(e) => setDoctorId(e.target.value)} className={input}>
            <option value="">All doctors</option>
            {doctors.items.map((doctor) => (
              <option key={doctor.id} value={doctor.id}>
                {doctor.name}
              </option>
            ))}
          </select>
        </div>
        <ErrorText>{appointments.error}</ErrorText>
        <Table head={["Date", "Doctor", "Token", "Patient", "Phone", "Status", ""]}>
          {appointments.items.map((a) => (
            <tr key={a.id}>
              <td>{a.date}</td>
              <td>{a.doctor_name}</td>
              <td>{a.token_number}</td>
              <td>{a.patient_name}</td>
              <td>{a.patient_phone}</td>
              <td>{a.status}</td>
              <td className="space-x-3">
                {a.status === "booked" && (
                  <>
                    <button className={link} onClick={() => appointments.change(`/admin/appointments/${a.id}`, { status: "completed" }, "PATCH")}>
                      Complete
                    </button>
                    <ConfirmButton
                      label="Cancel booking"
                      onConfirm={() => appointments.change(`/admin/appointments/${a.id}`, { status: "cancelled" }, "PATCH")}
                    />
                  </>
                )}
              </td>
            </tr>
          ))}
        </Table>
        {appointments.items.length === 0 && <p className="mt-3 text-sm text-slate-600">No bookings.</p>}
      </section>
    </>
  );
}
