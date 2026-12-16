export type Role = "user" | "admin";

export type User = { id: number; name: string; phone: string; role: Role };
