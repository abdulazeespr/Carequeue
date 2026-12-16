"use client";

import { useState, type FormEvent } from "react";
import type { Doctor } from "./types";
import { ErrorText, Table, input, link, primary } from "./ui";
import { useData } from "./useData";

export function DoctorsPanel() {
  const { items, error, change } = useData<Doctor>("/admin/doctors");
  const [editing, setEditing] = useState<Doctor | null>(null);

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const body = Object.fromEntries(new FormData(form));
    const saved = editing
      ? await change(`/admin/doctors/${editing.id}`, body, "PATCH")
      : await change("/admin/doctors", body, "POST");
    if (saved) {
      form.reset();
      setEditing(null);
    }
  }

  return (
    <section className="mt-6">
      <form key={editing?.id ?? "new"} onSubmit={save} className="flex flex-wrap gap-2">
        <input name="name" placeholder="Doctor name" aria-label="Doctor name" required defaultValue={editing?.name} className={input} />
        <input name="specialty" placeholder="Specialty" aria-label="Specialty" required defaultValue={editing?.specialty} className={input} />
        <input name="fee" type="number" min="0" step="0.01" placeholder="Fee" aria-label="Fee" required defaultValue={editing?.fee} className={input} />
        <button className={primary}>{editing ? "Save changes" : "Add doctor"}</button>
        {editing && (
          <button type="button" className={link} onClick={() => setEditing(null)}>
            Cancel edit
          </button>
        )}
      </form>
      <ErrorText>{error}</ErrorText>
      <Table head={["Name", "Specialty", "Fee", "Status", ""]}>
        {items.map((doctor) => (
          <tr key={doctor.id}>
            <td>{doctor.name}</td>
            <td>{doctor.specialty}</td>
            <td>{doctor.fee}</td>
            <td>{doctor.is_active ? "Active" : "Inactive"}</td>
            <td className="space-x-3">
              <button className={link} onClick={() => setEditing(doctor)}>
                Edit
              </button>
              <button
                className={link}
                onClick={() => change(`/admin/doctors/${doctor.id}`, { is_active: !doctor.is_active }, "PATCH")}
              >
                {doctor.is_active ? "Deactivate" : "Activate"}
              </button>
            </td>
          </tr>
        ))}
      </Table>
      <p className="mt-3 text-sm text-slate-600">
        Deactivating removes dates that have no bookings. To cancel booked dates, use Bookings.
      </p>
    </section>
  );
}
