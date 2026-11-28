import { DashboardForgotPasswordForm } from "@/components/dashboard/DashboardForgotPasswordForm";
import { PlatformLogo } from "@/components/dashboard/shell/PlatformLogo";

export default function DashboardForgotPasswordPage() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center gap-6 p-4">
      {/* D116: the platform's logo lockup, as on the login page. */}
      <PlatformLogo height={44} />
      <DashboardForgotPasswordForm />
    </main>
  );
}
