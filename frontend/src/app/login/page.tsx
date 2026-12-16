import { LoginForm } from "@/features/auth/LoginForm";

export default function PatientLogin() {
  return (
    <LoginForm
      title="Sign in to book an appointment"
      endpoint="/auth/login"
      redirectTo="/chat"
      fields={[
        { name: "name", label: "Name", type: "text", autoComplete: "name" },
        { name: "phone", label: "Phone number", type: "tel", autoComplete: "tel" },
      ]}
    />
  );
}
