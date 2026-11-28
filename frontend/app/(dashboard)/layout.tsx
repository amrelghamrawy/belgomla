import { Alexandria } from "next/font/google";

import { DashboardTheme } from "@/components/dashboard/shell/DashboardTheme";

// D116: Alexandria (D115) sets the dashboard's page and panel titles; everything else stays in IBM Plex Sans Arabic
// (D40, the root layout), its Latin and figures included. One variable file covers the 500 and 600 the titles use.
const alexandria = Alexandria({
  variable: "--font-alexandria",
  subsets: ["arabic", "latin"],
  display: "swap",
});

export default function DashboardLayout({ children }: LayoutProps<"/">) {
  return <DashboardTheme fontClassName={alexandria.variable}>{children}</DashboardTheme>;
}
