export type Doctor = {
  id: number;
  name: string;
  specialty: string;
  fee: string;
  is_active: boolean;
};

export type Schedule = {
  id: number;
  doctor_id: number;
  weekday: number;
  start_time: string;
  end_time: string;
  max_tokens: number;
  is_active: boolean;
};

export type DoctorSession = {
  id: number;
  doctor_name: string;
  date: string;
  start_time: string;
  end_time: string;
  max_tokens: number;
  last_token: number;
  status: "open" | "cancelled";
};

export type Appointment = {
  id: number;
  token_number: number;
  status: "booked" | "cancelled" | "completed";
  patient_name: string;
  patient_phone: string;
  doctor_name: string;
  date: string;
  start_time: string;
};

export const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

export const shortTime = (time: string) => time.slice(0, 5);
