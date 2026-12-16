import { LoginForm } from "@/features/auth/LoginForm";

export default function AdminLogin() {
  return (
    <LoginForm
      title="Admin sign in"
      endpoint="/auth/admin/login"
      redirectTo="/admin"
      fields={[
        { name: "phone", label: "Phone number", type: "tel", autoComplete: "username" },
        { name: "password", label: "Password", type: "password", autoComplete: "current-password" },
      ]}
    />
  );
}
