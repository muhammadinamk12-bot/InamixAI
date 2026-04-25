"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import {
  Activity,
  AlertTriangle,
  Bell,
  ChevronRight,
  Clock3,
  Eye,
  FolderOpen,
  LayoutDashboard,
  Lock,
  LogOut,
  Radar,
  Shield,
  ShieldAlert,
  Sparkles,
  UserCircle2,
  Waves,
} from "lucide-react";

import { getToken, logout } from "@/lib/auth";
import { TrustedDeviceList } from "@/components/dashboard/trusted-device-list";
import { AlertsPanel } from "@/components/dashboard/alerts-panel";
import { AIDecisionsPanel } from "@/components/dashboard/ai-decisions-panel";
import { BreachCheckPanel } from "@/components/dashboard/breach-check-panel";
import { LiveSimulationPanel } from "@/components/dashboard/live-simulation-panel";

type IdentityData = {
  name: string;
  email: string;
  phone: string;
};

type AlertSeverity = "low" | "medium" | "high";

type AlertItem = {
  id: string;
  title: string;
  description: string;
  severity: AlertSeverity;
  action: string;
  resolved: boolean;
};

type PreventionAction = {
  id: string;
  title: string;
  description: string;
  reduction: number;
  applied: boolean;
};

function calculateInitialState(data: IdentityData) {
  const alerts: AlertItem[] = [];
  const actions: PreventionAction[] = [];
  let score = 18;

  const email = data.email?.trim().toLowerCase() || "";
  const phone = data.phone?.trim() || "";
  const name = data.name?.trim() || "";

  if (email && email.includes("gmail")) {
    alerts.push({
      id: "phishing-risk",
      title: "High phishing target account",
      description:
        "High-frequency consumer email services are more aggressively targeted by impersonation campaigns.",
      severity: "medium",
      action: "Enable stronger sign-in protection and suspicious access review.",
      resolved: false,
    });

    actions.push({
      id: "enable-2fa",
      title: "Enable stronger sign-in protection",
      description:
        "Simulate 2FA and stronger verification to reduce phishing success.",
      reduction: 14,
      applied: false,
    });

    score += 15;
  }

  if (!phone) {
    alerts.push({
      id: "missing-phone",
      title: "Recovery identity incomplete",
      description:
        "No phone-backed recovery layer detected. Recovery abuse risk remains elevated.",
      severity: "high",
      action: "Add a recovery phone to strengthen identity control.",
      resolved: false,
    });

    actions.push({
      id: "add-phone",
      title: "Strengthen recovery identity",
      description:
        "Simulate adding phone-backed recovery and reducing recovery fraud risk.",
      reduction: 16,
      applied: false,
    });

    score += 19;
  }

  if (!name || name.length < 4) {
    alerts.push({
      id: "incomplete-profile",
      title: "Identity profile incomplete",
      description:
        "Weak profile consistency can increase impersonation and trust-layer attacks.",
      severity: "low",
      action: "Complete identity profile across protected surfaces.",
      resolved: false,
    });

    actions.push({
      id: "complete-profile",
      title: "Complete identity profile",
      description:
        "Simulate consistency improvements across user-facing identity records.",
      reduction: 8,
      applied: false,
    });

    score += 9;
  }

  actions.push({
    id: "exposure-sweep",
    title: "Run exposure reduction sweep",
    description:
      "Simulate minimizing unnecessary public identity exposure surfaces.",
    reduction: 10,
    applied: false,
  });

  return {
    alerts,
    actions,
    score: Math.min(score, 100),
  };
}

function severityClasses(severity: AlertSeverity) {
  if (severity === "high") {
    return {
      badge: "border-red-500/30 bg-red-500/10 text-red-300",
      dot: "bg-red-400",
      ring: "shadow-[0_0_40px_rgba(248,113,113,0.15)]",
    };
  }

  if (severity === "medium") {
    return {
      badge: "border-amber-500/30 bg-amber-500/10 text-amber-300",
      dot: "bg-amber-400",
      ring: "shadow-[0_0_40px_rgba(251,191,36,0.12)]",
    };
  }

  return {
    badge: "border-emerald-500/30 bg-emerald-500/10 text-emerald-300",
    dot: "bg-emerald-400",
    ring: "shadow-[0_0_40px_rgba(52,211,153,0.12)]",
  };
}

export default function DashboardPage() {
  const router = useRouter();

  const [identity, setIdentity] = useState<IdentityData | null>(null);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [actions, setActions] = useState<PreventionAction[]>([]);
  const [riskScore, setRiskScore] = useState(0);
  const [timeline, setTimeline] = useState<string[]>([]);
  const [cases, setCases] = useState<string[]>([]);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const token = getToken();

    if (!token) {
      router.push("/login");
      return;
    }

    const stored = localStorage.getItem("inamix_identity");

    if (!stored) {
      router.push("/onboarding");
      return;
    }

    const data: IdentityData = JSON.parse(stored);
    const initial = calculateInitialState(data);

    setIdentity(data);
    setAlerts(initial.alerts);
    setActions(initial.actions);
    setRiskScore(initial.score);

    setTimeline([
      "Protection workspace initialized",
      "Identity surface profile loaded",
      "Prevention scan activated",
      "Risk engine evaluating exposure patterns",
    ]);

    setCases([
      "Case #1042 · Exposure pattern review",
      "Case #1043 · Identity recovery strength check",
    ]);

    setReady(true);
  }, [router]);

  useEffect(() => {
    if (!ready) return;

    const interval = setInterval(() => {
      const updates = [
        "AI engine reviewed suspicious identity signals",
        "Prevention layer completed a live protection pass",
        "New anomaly pattern evaluated across monitored surfaces",
        "Exposure scan updated active prevention posture",
      ];

      setTimeline((prev) => [
        ...prev.slice(-6),
        updates[Math.floor(Math.random() * updates.length)],
      ]);
    }, 5000);

    return () => clearInterval(interval);
  }, [ready]);

  const unresolvedAlerts = useMemo(
    () => alerts.filter((item) => !item.resolved),
    [alerts]
  );

  const appliedCount = useMemo(
    () => actions.filter((item) => item.applied).length,
    [actions]
  );

  const riskSeries = useMemo(() => {
    const base = Math.max(riskScore - 18, 12);
    return [base, base + 8, base + 4, base + 12, base + 7, base + 15, riskScore];
  }, [riskScore]);

  function applyAction(actionId: string) {
    const target = actions.find((item) => item.id === actionId);
    if (!target || target.applied) return;

    setActions((prev) =>
      prev.map((item) =>
        item.id === actionId ? { ...item, applied: true } : item
      )
    );

    setRiskScore((prev) => Math.max(prev - target.reduction, 6));

    setTimeline((prev) => [
      ...prev.slice(-6),
      `${target.title} applied by prevention engine`,
    ]);

    if (actionId === "enable-2fa") {
      setAlerts((prev) =>
        prev.map((item) =>
          item.id === "phishing-risk"
            ? {
                ...item,
                resolved: true,
                action: "Sign-in protection strengthened.",
              }
            : item
        )
      );
    }

    if (actionId === "add-phone") {
      setAlerts((prev) =>
        prev.map((item) =>
          item.id === "missing-phone"
            ? {
                ...item,
                resolved: true,
                action: "Recovery identity upgraded.",
              }
            : item
        )
      );

      setIdentity((prev) =>
        prev
          ? {
              ...prev,
              phone: prev.phone || "+92 protected recovery layer",
            }
          : prev
      );
    }

    if (actionId === "complete-profile") {
      setAlerts((prev) =>
        prev.map((item) =>
          item.id === "incomplete-profile"
            ? {
                ...item,
                resolved: true,
                action: "Identity profile consistency restored.",
              }
            : item
        )
      );
    }

    if (actionId === "exposure-sweep") {
      setAlerts((prev) =>
        prev.map((item) =>
          item.resolved
            ? item
            : {
                ...item,
                action: `${item.action} Exposure minimization pass completed.`,
              }
        )
      );
    }
  }

  if (!ready || !identity) {
    return (
      <main className="min-h-screen bg-[#050816] px-6 py-10 text-white">
        <div className="mx-auto max-w-7xl">
          <div className="rounded-[28px] border border-white/10 bg-white/5 p-6 text-sm text-white/70 backdrop-blur-xl">
            Loading dark prevention workspace...
          </div>
        </div>
      </main>
    );
  }

  const maxPoint = Math.max(...riskSeries, 100);

  return (
    <main className="min-h-screen bg-[#050816] text-white">
      <div className="flex min-h-screen">
        <aside className="hidden w-[280px] shrink-0 border-r border-white/10 bg-[#060b1c] px-5 py-6 lg:flex lg:flex-col">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-violet-500/30 bg-violet-500/10 shadow-[0_0_30px_rgba(139,92,246,0.25)]">
              <Shield className="h-6 w-6 text-violet-300" />
            </div>
            <div>
              <p className="text-2xl font-semibold tracking-tight">InamixAI</p>
              <p className="text-sm text-white/45">
                Prevention intelligence layer
              </p>
            </div>
          </div>

          <div className="mt-8 space-y-2">
            {[
              { label: "Dashboard", icon: LayoutDashboard, active: true },
              { label: "Risk Overview", icon: Radar },
              { label: "Alerts", icon: Bell },
              { label: "Cases", icon: FolderOpen },
              { label: "Prevention", icon: ShieldAlert },
              { label: "Activity", icon: Activity },
            ].map((item) => {
              const Icon = item.icon;

              return (
                <button
                  key={item.label}
                  className={`flex w-full items-center gap-3 rounded-2xl px-4 py-3 text-left transition ${
                    item.active
                      ? "border border-violet-500/30 bg-violet-500/15 text-white shadow-[0_0_30px_rgba(139,92,246,0.18)]"
                      : "text-white/65 hover:bg-white/5 hover:text-white"
                  }`}
                >
                  <Icon className="h-5 w-5" />
                  <span className="text-sm font-medium">{item.label}</span>
                </button>
              );
            })}
          </div>

          <div className="mt-8 rounded-[28px] border border-white/10 bg-gradient-to-br from-violet-500/15 to-cyan-500/10 p-5 shadow-[0_0_40px_rgba(34,211,238,0.08)]">
            <p className="text-sm uppercase tracking-[0.2em] text-white/45">
              Engine status
            </p>
            <p className="mt-3 text-xl font-semibold">Live protection active</p>
            <p className="mt-2 text-sm leading-6 text-white/60">
              Identity prevention signals, anomaly scoring, and response
              workflows are running.
            </p>

            <div className="mt-5 h-16 rounded-2xl border border-white/10 bg-[#091227] p-3">
              <div className="flex h-full items-end gap-1.5">
                {[18, 32, 26, 45, 28, 54, 41, 63, 46, 58, 76, 65].map(
                  (h, i) => (
                    <div
                      key={i}
                      className="w-full rounded-full bg-gradient-to-t from-cyan-500 to-violet-500"
                      style={{ height: `${h}%` }}
                    />
                  )
                )}
              </div>
            </div>
          </div>

          <div className="mt-auto rounded-[28px] border border-white/10 bg-white/5 p-4">
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-full bg-white/10">
                <UserCircle2 className="h-6 w-6 text-white/80" />
              </div>
              <div className="min-w-0">
                <p className="truncate text-sm font-medium text-white">
                  {identity.name || "Protected User"}
                </p>
                <p className="truncate text-xs text-white/45">
                  {identity.email}
                </p>
              </div>
            </div>
          </div>
        </aside>

        <div className="flex-1">
          <header className="border-b border-white/10 bg-[#060b1c]/80 backdrop-blur-xl">
            <div className="mx-auto flex max-w-[1600px] items-center justify-between px-6 py-5">
              <div>
                <p className="text-sm text-white/45">Welcome back</p>
                <h1 className="text-3xl font-semibold tracking-tight text-white">
                  Your identity is being protected
                </h1>
                <div className="mt-2 inline-flex items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1 text-sm text-emerald-300">
                  <span className="h-2 w-2 rounded-full bg-emerald-400" />
                  Live prevention active
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="hidden rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white/60 md:block">
                  <p>{new Date().toLocaleDateString()}</p>
                  <p className="mt-1 text-lg font-semibold text-white">
                    {new Date().toLocaleTimeString()}
                  </p>
                </div>

                <button className="rounded-2xl border border-white/10 bg-white/5 p-3 text-white/70 transition hover:bg-white/10 hover:text-white">
                  <Bell className="h-5 w-5" />
                </button>

                <button
                  onClick={() => {
                    logout();
                    router.push("/login");
                  }}
                  className="rounded-2xl border border-white/10 bg-white/5 p-3 text-white/70 transition hover:bg-white/10 hover:text-white"
                >
                  <LogOut className="h-5 w-5" />
                </button>
              </div>
            </div>
          </header>

          <section className="mx-auto max-w-[1600px] px-6 py-8">
            <div className="space-y-6">
              <p className="text-sm text-white/60">
                Start here: scan your email to detect identity exposure.
              </p>

              <BreachCheckPanel
                onBreachChecked={() => {
                  setTimeline((prev) => [
                    ...prev.slice(-6),
                    "Real breach check completed and alerts were refreshed.",
                  ]);
                }}
                onTimelineEvent={(event) => {
                  setTimeline((prev) => [...prev.slice(-6), event]);
                }}
              />

              <div className="grid gap-6 xl:grid-cols-[1.15fr_1.85fr]">
                <div className="rounded-[30px] border border-white/10 bg-[#0a1124] p-6 shadow-[0_0_60px_rgba(99,102,241,0.08)]">
                  <div className="flex items-start justify-between">
                    <div>
                      <p className="text-sm uppercase tracking-[0.16em] text-white/45">
                        Live risk score
                      </p>
                      <p className="mt-2 text-6xl font-semibold tracking-tight">
                        {riskScore}
                      </p>
                      <p className="mt-1 text-base text-red-300">
                        {riskScore >= 70
                          ? "High risk"
                          : riskScore >= 40
                            ? "Moderate risk"
                            : "Protected posture"}
                      </p>
                    </div>

                    <div className="rounded-2xl border border-red-500/20 bg-red-500/10 px-3 py-1 text-xs font-semibold uppercase tracking-[0.16em] text-red-300">
                      Active
                    </div>
                  </div>

                  <div className="relative mx-auto mt-8 flex h-60 w-60 items-center justify-center rounded-full">
                    <div className="absolute inset-0 rounded-full bg-[conic-gradient(from_180deg,_#7c3aed_0%,_#ec4899_35%,_#f97316_70%,_#7c3aed_100%)] p-[12px] shadow-[0_0_80px_rgba(168,85,247,0.28)]">
                      <div className="flex h-full w-full items-center justify-center rounded-full bg-[#08101f]" />
                    </div>
                    <div className="relative z-10 text-center">
                      <p className="text-5xl font-semibold">{riskScore}</p>
                      <p className="mt-1 text-lg text-white/55">/100</p>
                    </div>
                  </div>

                  <div className="mt-6 grid grid-cols-2 gap-4">
                    <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                      <p className="text-sm text-white/45">Open alerts</p>
                      <p className="mt-2 text-3xl font-semibold">
                        {unresolvedAlerts.length}
                      </p>
                    </div>
                    <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                      <p className="text-sm text-white/45">Applied actions</p>
                      <p className="mt-2 text-3xl font-semibold text-emerald-300">
                        {appliedCount}
                      </p>
                    </div>
                  </div>
                </div>

                <div className="rounded-[30px] border border-white/10 bg-[#0a1124] p-6 shadow-[0_0_60px_rgba(236,72,153,0.07)]">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm uppercase tracking-[0.16em] text-white/45">
                        Risk score over time
                      </p>
                      <h2 className="mt-2 text-2xl font-semibold tracking-tight">
                        Exposure movement · 7 day view
                      </h2>
                    </div>

                    <div className="rounded-2xl border border-white/10 bg-white/5 px-4 py-2 text-sm text-white/65">
                      7 Days
                    </div>
                  </div>

                  <div className="mt-8">
                    <div className="flex h-72 items-end gap-3 rounded-[28px] border border-white/10 bg-[#08101f] p-5">
                      {riskSeries.map((point, index) => (
                        <div
                          key={index}
                          className="flex h-full flex-1 flex-col justify-end gap-3"
                        >
                          <div className="relative flex flex-1 items-end">
                            <div className="absolute bottom-0 left-1/2 h-full w-px -translate-x-1/2 bg-white/5" />
                            <div
                              className="relative w-full rounded-t-[18px] bg-gradient-to-t from-fuchsia-500/70 via-violet-500/70 to-cyan-400/80 shadow-[0_0_30px_rgba(217,70,239,0.22)]"
                              style={{
                                height: `${(point / maxPoint) * 100}%`,
                              }}
                            />
                          </div>
                          <p className="text-center text-xs text-white/35">
                            D{index + 1}
                          </p>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>

              <div className="grid gap-6 xl:grid-cols-4">
                {[
                  {
                    title: "Total alerts",
                    value: String(unresolvedAlerts.length),
                    note: "High-priority signals",
                    icon: AlertTriangle,
                    tint: "from-red-500/20 to-pink-500/10 text-red-300",
                  },
                  {
                    title: "Active cases",
                    value: String(cases.length),
                    note: "In prevention review",
                    icon: FolderOpen,
                    tint: "from-cyan-500/20 to-blue-500/10 text-cyan-300",
                  },
                  {
                    title: "Monitoring",
                    value: "98%",
                    note: "Coverage active",
                    icon: Eye,
                    tint: "from-emerald-500/20 to-teal-500/10 text-emerald-300",
                  },
                  {
                    title: "Prevention score",
                    value: `${Math.max(100 - riskScore, 12)}%`,
                    note: "Improving posture",
                    icon: Shield,
                    tint: "from-violet-500/20 to-fuchsia-500/10 text-violet-300",
                  },
                ].map((card) => {
                  const Icon = card.icon;

                  return (
                    <div
                      key={card.title}
                      className="rounded-[26px] border border-white/10 bg-[#0a1124] p-5 shadow-[0_0_40px_rgba(59,130,246,0.05)]"
                    >
                      <div className="flex items-center justify-between">
                        <div
                          className={`flex h-14 w-14 items-center justify-center rounded-2xl border border-white/10 bg-gradient-to-br ${card.tint}`}
                        >
                          <Icon className="h-6 w-6" />
                        </div>
                        <Sparkles className="h-5 w-5 text-white/20" />
                      </div>

                      <p className="mt-5 text-sm uppercase tracking-[0.16em] text-white/45">
                        {card.title}
                      </p>
                      <p className="mt-2 text-4xl font-semibold tracking-tight">
                        {card.value}
                      </p>
                      <p className="mt-2 text-sm text-white/55">{card.note}</p>
                    </div>
                  );
                })}
              </div>

              <div className="rounded-[30px] border border-red-500/20 bg-gradient-to-r from-red-950/50 via-[#170c1f] to-[#0a1124] p-6 shadow-[0_0_60px_rgba(239,68,68,0.08)]">
                <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
                  <div className="flex items-start gap-4">
                    <div className="flex h-16 w-16 items-center justify-center rounded-2xl border border-red-500/20 bg-red-500/10">
                      <AlertTriangle className="h-8 w-8 text-red-300" />
                    </div>

                    <div>
                      <p className="text-sm uppercase tracking-[0.16em] text-red-200/70">
                        Critical alert
                      </p>
                      <h2 className="mt-2 text-3xl font-semibold tracking-tight text-white">
                        Identity exposure requires immediate action
                      </h2>
                      <p className="mt-3 max-w-3xl text-sm leading-7 text-white/65">
                        Prevention engine indicates elevated takeover or
                        impersonation risk on one or more connected identity
                        surfaces.
                      </p>
                    </div>
                  </div>

                  <button className="inline-flex items-center justify-center rounded-2xl border border-red-400/25 bg-red-500/10 px-5 py-3 text-sm font-medium text-red-200 transition hover:bg-red-500/20">
                    Take action now
                  </button>
                </div>
              </div>

              <div className="grid gap-6 xl:grid-cols-[1.1fr_1.25fr]">
                <div className="rounded-[30px] border border-white/10 bg-[#0a1124] p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm uppercase tracking-[0.16em] text-white/45">
                        Live activity timeline
                      </p>
                      <h2 className="mt-2 text-2xl font-semibold tracking-tight">
                        Prevention activity
                      </h2>
                    </div>
                    <Clock3 className="h-5 w-5 text-white/25" />
                  </div>

                  <div className="mt-6 space-y-4">
                    {timeline
                      .slice()
                      .reverse()
                      .map((item, index) => (
                        <div key={`${item}-${index}`} className="flex gap-4">
                          <div className="flex flex-col items-center">
                            <div className="h-3 w-3 rounded-full bg-violet-400 shadow-[0_0_14px_rgba(167,139,250,0.8)]" />
                            {index !== timeline.length - 1 ? (
                              <div className="mt-2 h-14 w-px bg-gradient-to-b from-violet-500/70 to-transparent" />
                            ) : null}
                          </div>

                          <div className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white/75">
                            {item}
                          </div>
                        </div>
                      ))}
                  </div>
                </div>

                <div className="rounded-[30px] border border-white/10 bg-[#0a1124] p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm uppercase tracking-[0.16em] text-white/45">
                        Active cases
                      </p>
                      <h2 className="mt-2 text-2xl font-semibold tracking-tight">
                        Investigations
                      </h2>
                    </div>

                    <button className="text-sm text-violet-300 transition hover:text-violet-200">
                      View all
                    </button>
                  </div>

                  <div className="mt-6 space-y-4">
                    {cases.map((item, index) => (
                      <div
                        key={`${item}-${index}`}
                        className="flex items-center justify-between rounded-2xl border border-white/10 bg-white/5 px-4 py-4"
                      >
                        <div className="flex items-center gap-3">
                          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-violet-500/10 text-violet-300">
                            <FolderOpen className="h-5 w-5" />
                          </div>
                          <div>
                            <p className="text-sm font-medium text-white">
                              {item}
                            </p>
                            <p className="mt-1 text-xs text-white/45">
                              Prevention workflow in progress
                            </p>
                          </div>
                        </div>

                        <div className="rounded-full border border-amber-500/20 bg-amber-500/10 px-3 py-1 text-xs font-medium text-amber-300">
                          Open
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              <div className="grid gap-6 xl:grid-cols-3">
                <div className="rounded-[30px] border border-white/10 bg-[#0a1124] p-6">
                  <div className="flex items-center gap-3">
                    <Sparkles className="h-5 w-5 text-violet-300" />
                    <h2 className="text-xl font-semibold tracking-tight">
                      AI recommendations
                    </h2>
                  </div>

                  <div className="mt-6 space-y-4">
                    {actions.map((item) => (
                      <div
                        key={item.id}
                        className="rounded-2xl border border-white/10 bg-white/5 p-4"
                      >
                        <div className="flex items-start justify-between gap-4">
                          <div>
                            <p className="text-sm font-semibold text-white">
                              {item.title}
                            </p>
                            <p className="mt-2 text-sm leading-6 text-white/55">
                              {item.description}
                            </p>
                            <p className="mt-3 text-xs uppercase tracking-[0.14em] text-white/35">
                              Risk reduction −{item.reduction}%
                            </p>
                          </div>

                          <button
                            type="button"
                            onClick={() => applyAction(item.id)}
                            disabled={item.applied}
                            className="inline-flex rounded-xl border border-violet-500/20 bg-violet-500/10 px-3 py-2 text-xs font-semibold text-violet-200 transition hover:bg-violet-500/20 disabled:cursor-not-allowed disabled:border-white/10 disabled:bg-white/10 disabled:text-white/35"
                          >
                            {item.applied ? "Applied" : "Apply"}
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="rounded-[30px] border border-white/10 bg-[#0a1124] p-6">
                  <div className="flex items-center gap-3">
                    <Waves className="h-5 w-5 text-fuchsia-300" />
                    <h2 className="text-xl font-semibold tracking-tight">
                      Risk distribution
                    </h2>
                  </div>

                  <div className="mt-8 flex items-center justify-center">
                    <div className="relative flex h-56 w-56 items-center justify-center rounded-full bg-[conic-gradient(#ef4444_0_38%,#f59e0b_38%_62%,#8b5cf6_62%_82%,#22c55e_82%_100%)] p-5 shadow-[0_0_70px_rgba(217,70,239,0.18)]">
                      <div className="flex h-full w-full items-center justify-center rounded-full bg-[#08101f]">
                        <div className="text-center">
                          <p className="text-4xl font-semibold">{riskScore}</p>
                          <p className="mt-1 text-sm text-white/45">
                            Total risk
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="mt-8 space-y-3 text-sm">
                    {[
                      ["Identity exposure", "45%", "bg-red-400"],
                      ["Account security", "25%", "bg-amber-400"],
                      ["Personal data", "20%", "bg-violet-400"],
                      ["Social engineering", "10%", "bg-emerald-400"],
                    ].map(([label, value, dot]) => (
                      <div
                        key={label}
                        className="flex items-center justify-between text-white/70"
                      >
                        <div className="flex items-center gap-3">
                          <span
                            className={`h-2.5 w-2.5 rounded-full ${dot}`}
                          />
                          <span>{label}</span>
                        </div>
                        <span>{value}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="rounded-[30px] border border-white/10 bg-[#0a1124] p-6">
                  <div className="flex items-center gap-3">
                    <Radar className="h-5 w-5 text-cyan-300" />
                    <h2 className="text-xl font-semibold tracking-tight">
                      Monitoring coverage
                    </h2>
                  </div>

                  <div className="mt-6 rounded-[26px] border border-white/10 bg-[#08101f] p-5">
                    <div className="grid grid-cols-2 gap-3 text-sm text-white/70">
                      {[
                        "Dark web",
                        "Surface web",
                        "Social media",
                        "Breach databases",
                        "Public records",
                        "Identity graph",
                      ].map((item) => (
                        <div
                          key={item}
                          className="rounded-2xl border border-emerald-500/15 bg-emerald-500/10 px-3 py-3 text-emerald-300"
                        >
                          {item}
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="mt-6 space-y-3">
                    {[
                      "Email coverage active",
                      "Phone-linked signals active",
                      "Open-web exposure scan active",
                      "Identity behavior scoring active",
                    ].map((item) => (
                      <div
                        key={item}
                        className="flex items-center justify-between rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm"
                      >
                        <span className="text-white/70">{item}</span>
                        <span className="rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1 text-xs font-semibold uppercase tracking-[0.14em] text-emerald-300">
                          Active
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              <div className="rounded-[30px] border border-white/10 bg-[#0a1124] p-6">
                <div className="flex flex-col gap-5 xl:flex-row xl:items-center xl:justify-between">
                  <div>
                    <p className="text-sm uppercase tracking-[0.16em] text-white/45">
                      System status
                    </p>
                    <h2 className="mt-2 text-2xl font-semibold tracking-tight">
                      Prevention engine health
                    </h2>
                  </div>

                  <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
                    {[
                      { label: "AI engine", value: "Active", icon: Sparkles },
                      { label: "Threat intel", value: "Updated", icon: Radar },
                      { label: "Response time", value: "142ms", icon: Activity },
                      { label: "Uptime", value: "99.98%", icon: Clock3 },
                      { label: "Shield layer", value: "Live", icon: Lock },
                    ].map((item) => {
                      const Icon = item.icon;

                      return (
                        <div
                          key={item.label}
                          className="rounded-2xl border border-white/10 bg-white/5 px-4 py-4"
                        >
                          <div className="flex items-center gap-2 text-white/45">
                            <Icon className="h-4 w-4" />
                            <span className="text-xs uppercase tracking-[0.14em]">
                              {item.label}
                            </span>
                          </div>
                          <p className="mt-3 text-lg font-semibold text-emerald-300">
                            {item.value}
                          </p>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>

              <div className="rounded-[30px] border border-white/10 bg-[#0a1124] p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm uppercase tracking-[0.16em] text-white/45">
                      Prevention alerts
                    </p>
                    <h2 className="mt-2 text-2xl font-semibold tracking-tight">
                      Active warning signals
                    </h2>
                  </div>

                  <button className="inline-flex items-center gap-2 text-sm text-violet-300 transition hover:text-violet-200">
                    View details <ChevronRight className="h-4 w-4" />
                  </button>
                </div>

                <div className="mt-6 space-y-4">
                  {alerts.length === 0 ? (
                    <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/10 p-4 text-sm text-emerald-300">
                      No active risks detected.
                    </div>
                  ) : (
                    alerts.map((alert) => {
                      const style = severityClasses(alert.severity);

                      return (
                        <div
                          key={alert.id}
                          className={`rounded-[24px] border bg-white/[0.03] p-5 ${style.badge} ${style.ring} ${
                            alert.resolved ? "opacity-65" : ""
                          }`}
                        >
                          <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
                            <div className="flex items-start gap-4">
                              <div
                                className={`mt-1 h-3.5 w-3.5 rounded-full ${style.dot}`}
                              />
                              <div>
                                <p className="text-lg font-semibold text-white">
                                  {alert.title}
                                  {alert.resolved ? " • Resolved" : ""}
                                </p>
                                <p className="mt-2 max-w-3xl text-sm leading-7 text-white/70">
                                  {alert.description}
                                </p>
                                <p className="mt-3 text-sm font-medium text-white/90">
                                  👉 {alert.action}
                                </p>
                              </div>
                            </div>

                            <div className="rounded-full border border-current px-3 py-1 text-xs font-semibold uppercase tracking-[0.14em]">
                              {alert.severity}
                            </div>
                          </div>
                        </div>
                      );
                    })
                  )}
                </div>
              </div>

              <div className="space-y-6">
                <TrustedDeviceList
                  onTimelineEvent={(event) => {
                    setTimeline((prev) => [...prev.slice(-6), event]);
                  }}
                  onCaseUpdate={(event) => {
                    setCases((prev) => [...prev.slice(-3), event]);
                  }}
                />

                <AlertsPanel />

                <AIDecisionsPanel />

                <LiveSimulationPanel
                  onTimelineEvent={(event) => {
                    setTimeline((prev) => [...prev.slice(-6), event]);
                  }}
                  onCaseUpdate={(event) => {
                    setCases((prev) => [...prev.slice(-3), event]);
                  }}
                />
              </div>
            </div>
          </section>
        </div>
      </div>
    </main>
  );
}