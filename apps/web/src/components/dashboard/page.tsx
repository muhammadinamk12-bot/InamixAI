import { cookies } from "next/headers";
import { DashboardOverviewClient } from "@/components/dashboard/overview/dashboard-overview-client";
import { TrustedDeviceList } from "@/components/dashboard/trusted-device-list";
import { fetchDashboardOverview } from "@/lib/dashboard";

export default async function DashboardPage() {
  let data = null;
  let error: string | null = null;
  let token = "";

  try {
    const cookieStore = cookies();
    token =
      cookieStore.get("access_token")?.value ||
      cookieStore.get("token")?.value ||
      "";

    data = await fetchDashboardOverview(token);
  } catch (err) {
    error =
      err instanceof Error
        ? err.message
        : "Failed to load dashboard overview.";
  }

  if (error || !data) {
    return (
      <div className="min-h-screen bg-slate-950 p-6 text-white">
        <div className="mx-auto max-w-7xl rounded-3xl border border-red-500/20 bg-red-500/10 p-6">
          <h1 className="text-2xl font-semibold">Dashboard failed to load</h1>

          <p className="mt-3 text-sm text-slate-300">
            {error || "Unknown dashboard error."}
          </p>

          <p className="mt-2 text-sm text-slate-400">
            Make sure your backend is running and your auth token is available
            to the frontend.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-950 p-6">
      <div className="mx-auto flex max-w-7xl flex-col gap-6">
        <DashboardOverviewClient initialData={data} token={token} />

        <TrustedDeviceList />
      </div>
    </div>
  );
}