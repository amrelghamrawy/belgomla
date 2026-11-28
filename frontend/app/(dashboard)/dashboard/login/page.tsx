import { Suspense } from "react";

import { DashboardLoginForm } from "@/components/dashboard/DashboardLoginForm";
import { PlatformLogo } from "@/components/dashboard/shell/PlatformLogo";

export default function DashboardLoginPage() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center gap-6 p-4">
      {/* D104, D116: the platform's logo lockup over the sign-in; the store's identity starts once inside. */}
      <PlatformLogo height={44} />
      {/* The form reads ?next=; useSearchParams needs a Suspense boundary under cacheComponents. */}
      <Suspense>
        <DashboardLoginForm />
      </Suspense>
    </main>
  );
}
