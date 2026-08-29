import { RegisterForm } from "@/components/auth/RegisterForm";

export default function RegisterPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-4">
      <div className="mb-8 text-center">
        <h1 className="text-2xl font-semibold text-indigo-900">SMA Tuteur</h1>
        <p className="mt-1 text-sm text-slate-600">Créer un compte</p>
      </div>
      <RegisterForm />
    </div>
  );
}
