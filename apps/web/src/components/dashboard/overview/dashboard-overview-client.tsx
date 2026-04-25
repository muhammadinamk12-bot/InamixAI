"use client";

import { useMemo, useState } from "react";
import { DashboardOverview, updateRiskAlert } from "@/lib/dashboard";
import { DashboardOverviewScreen } from "./dashboard-overview-screen";

type Props = {
  initialData: DashboardOverview;
  token?: string;
};

export function DashboardOverviewClient({ initialData, token }: Props) {
  const [data, setData] = useState<DashboardOverview>(initialData);
  const [busyAlertId, setBusyAlertId] = useState<string | null>(null);

  const computedData = useMemo(() => {
    const recentAlerts = data.recent_alerts;
    const openAlerts = recentAlerts.filter((alert) => alert.status !== "resolved").length;
    const criticalAlerts = recentAlerts.filter(
      (alert) => alert.status !== "resolved" && alert.severity === "critical"
    ).length;

    const severityMap = {
      critical: 0,
      high: 0,
      medium: 0,
      low: 0,
    };

    for (const alert of recentAlerts) {
      const key = alert.severity as keyof typeof severityMap;
      if (key in severityMap) {
        severityMap[key] += 1;
      }
    }

    return {
      ...data,
      open_alerts: openAlerts,
      critical_alerts: criticalAlerts,
      severity_breakdown: [
        { severity: "critical", count: severityMap.critical },
        { severity: "high", count: severityMap.high },
        { severity: "medium", count: severityMap.medium },
        { severity: "low", count: severityMap.low },
      ],
    };
  }, [data]);

  async function handleMarkAsRead(alertId: string) {
    const previous = data;
    setBusyAlertId(alertId);

    setData((current) => ({
      ...current,
      recent_alerts: current.recent_alerts.map((alert) =>
        alert.id === alertId ? { ...alert, is_read: true } : alert
      ),
    }));

    try {
      const updated = await updateRiskAlert(alertId, { is_read: true }, token);
      setData((current) => ({
        ...current,
        recent_alerts: current.recent_alerts.map((alert) =>
          alert.id === alertId ? updated : alert
        ),
      }));
    } catch (error) {
      setData(previous);
      console.error(error);
    } finally {
      setBusyAlertId(null);
    }
  }

  async function handleResolve(alertId: string) {
    const previous = data;
    setBusyAlertId(alertId);

    setData((current) => ({
      ...current,
      recent_alerts: current.recent_alerts.map((alert) =>
        alert.id === alertId
          ? { ...alert, status: "resolved", is_read: true }
          : alert
      ),
    }));

    try {
      const updated = await updateRiskAlert(
        alertId,
        { status: "resolved", is_read: true },
        token
      );
      setData((current) => ({
        ...current,
        recent_alerts: current.recent_alerts.map((alert) =>
          alert.id === alertId ? updated : alert
        ),
      }));
    } catch (error) {
      setData(previous);
      console.error(error);
    } finally {
      setBusyAlertId(null);
    }
  }

  return (
    <DashboardOverviewScreen
      data={computedData}
      busyAlertId={busyAlertId}
      onMarkAsRead={handleMarkAsRead}
      onResolve={handleResolve}
    />
  );
}