import { DashboardOverview } from "@/lib/dashboard";
import { OverviewStatsGrid } from "./overview-stats-grid";
import { RecentAlertsPanel } from "./recent-alerts-panel";
import { RiskHistoryPanel } from "./risk-history-panel";
import { SeverityBreakdownPanel } from "./severity-breakdown-panel";
import { CriticalAlertBanner } from "./critical-alert-banner";

type Props = {
  data: DashboardOverview;
  busyAlertId?: string | null;
  onMarkAsRead?: (alertId: string) => void;
  onResolve?: (alertId: string) => void;
};

function getRiskTone(band: string) {
  if (band === "critical") return "critical";
  if (band === "high") return "high";
  if (band === "medium") return "medium";
  if (band === "low") return "low";
  return "neutral";
}

export function DashboardOverviewScreen({
  data,
  busyAlertId,
  onMarkAsRead,
  onResolve,
}: Props) {
  const stats = [
    {
      label: "Active risk score",
      value: data.active_risk_score,
      hint: `Current engine band: ${data.active_risk_band}`,
      tone: getRiskTone(data.active_risk_band),
    },
    {
      label: "Open alerts",
      value: data.open_alerts,
      hint: "Alerts that still need attention.",
      tone: data.open_alerts > 0 ? "high" : "low",
    },
    {
      label: "Critical alerts",
      value: data.critical_alerts,
      hint: "Highest-severity prevention cases.",
      tone: data.critical_alerts > 0 ? "critical" : "low",
    },
    {
      label: "Suspicious sessions",
      value: data.suspicious_sessions,
      hint: "Sessions currently flagged by the engine.",
      tone: data.suspicious_sessions > 0 ? "medium" : "low",
    },
  ] as const;

  return (
    <div className="space-y-6">

      {/* 🔴 CRITICAL BANNER */}
      <CriticalAlertBanner criticalCount={data.critical_alerts} />

      <OverviewStatsGrid stats={[...stats]} />

      <div className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <RecentAlertsPanel
          alerts={data.recent_alerts}
          busyAlertId={busyAlertId}
          onMarkAsRead={onMarkAsRead}
          onResolve={onResolve}
        />
        <SeverityBreakdownPanel items={data.severity_breakdown} />
      </div>

      <RiskHistoryPanel items={data.risk_history} />
    </div>
  );
}