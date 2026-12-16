"use client";

import { useState, type FormEvent } from "react";
import { WEEKDAYS, shortTime, type Doctor, type Schedule } from "./types";
import { ErrorText, Table, input, link, primary } from "./ui";
import { useData } from "./useData";

export function SchedulesPanel() {
  const doctors = useData<Doctor>("/admin/doctors");
  const { items, error, change } = useData<Schedule>("/admin/schedules");
  const [editing, setEditing] = useState<Schedule | null>(null);
  const doctorName = (id: number) => doctors.items.find((d) => d.id === id)?.name ?? "";

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const body = Object.fromEntries(new FormData(form));
    const saved = editing
      ? await change(`/admin/schedules/${editing.id}`, body, "PATCH")
      : await change("/admin/schedules", body, "POST");
    if (saved) {
      form.reset();
      setEditing(null);
    }
  }

  return (
    <section className="mt-6">
      <form key={`${editing?.id ?? "new"}-${doctors.items.length}`} onSubmit={save} className="flex flex-wrap items-end gap-2 text-sm">
        <label>
          Doctor
          <select name="doctor_id" required disabled={!!editing} defaultValue={editing?.doctor_id} className={`${input} block`}>
            {doctors.items.map((doctor) => (
              <option key={doctor.id} value={doctor.id}>
                {doctor.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Day
          <select name="weekday" defaultValue={editing?.weekday ?? 0} className={`${input} block`}>
            {WEEKDAYS.map((day, index) => (
              <option key={day} value={index}>
                {day}
              </option>
            ))}
          </select>
        </label>
        <label>
          Start
          <input name="start_time" type="time" required defaultValue={editing && shortTime(editing.start_time) || "09:00"} className={`${input} block`} />
        </label>
        <label>
          End
          <input name="end_time" type="time" required defaultValue={editing && shortTime(editing.end_time) || "12:00"} className={`${input} block`} />
        </label>
        <label>
          Max tokens
          <input name="max_tokens" type="number" min="1" max="500" required defaultValue={editing?.max_tokens ?? 20} className={`${input} block w-24`} />
        </label>
        <button className={primary}>{editing ? "Save changes" : "Add schedule"}</button>
        {editing && (
          <button type="button" className={link} onClick={() => setEditing(null)}>
            Cancel edit
          </button>
        )}
      </form>
      <ErrorText>{error}</ErrorText>
      <Table head={["Doctor", "Day", "Time", "Max tokens", "Status", ""]}>
        {items.map((schedule) => (
          <tr key={schedule.id}>
            <td>{doctorName(schedule.doctor_id)}</td>
            <td>{WEEKDAYS[schedule.weekday]}</td>
            <td>
              {shortTime(schedule.start_time)} to {shortTime(schedule.end_time)}
            </td>
            <td>{schedule.max_tokens}</td>
            <td>{schedule.is_active ? "Active" : "Inactive"}</td>
            <td className="space-x-3">
              <button className={link} onClick={() => setEditing(schedule)}>
                Edit
              </button>
              <button
                className={link}
                onClick={() => change(`/admin/schedules/${schedule.id}`, { is_active: !schedule.is_active }, "PATCH")}
              >
                {schedule.is_active ? "Deactivate" : "Activate"}
              </button>
            </td>
          </tr>
        ))}
      </Table>
      <p className="mt-3 text-sm text-slate-600">
        Changes apply to the next 7 days. Dates that already have bookings stay as they were.
      </p>
    </section>
  );
}
