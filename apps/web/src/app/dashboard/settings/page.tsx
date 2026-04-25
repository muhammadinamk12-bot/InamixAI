import Link from "next/link";
import {
  UserCircle2,
  Mail,
  ShieldCheck,
  CreditCard,
  LogOut,
  Sparkles,
  BadgeCheck,
  LockKeyhole,
} from "lucide-react";

export default function SettingsPage() {
  const user = {
    name: "Inamix Workspace",
    email: "admin@inamix.ai",
    role: "Owner",
    version: "v0.1.0",
    plan: "Starter",
    billingStatus: "Inactive",
  };

  return (
    <div className="space-y-6">
      <div className="rounded-[28px] border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full border border-cyan-200 bg-cyan-50 px-3 py-1 text-xs font-semibold text-cyan-700">
              <Sparkles size={14} />
              Workspace settings
            </div>
            <h1 className="mt-4 text-3xl font-semibold tracking-tight text-slate-950">
              Settings
            </h1>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
              Manage account identity, subscription, security preferences, and workspace controls.
            </p>
          </div>

          <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-slate-950 text-white shadow-sm">
            <UserCircle2 size={30} />
          </div>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
        <div className="space-y-6">
          <section className="rounded-[28px] border border-slate-200 bg-white p-6 shadow-sm">
            <div className="mb-5 flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-slate-100 text-slate-700">
                <UserCircle2 size={22} />
              </div>
              <div>
                <h2 className="text-lg font-semibold text-slate-950">
                  Account profile
                </h2>
                <p className="text-sm text-slate-500">
                  Basic workspace and account identity details.
                </p>
              </div>
            </div>

            <div className="grid gap-4 md:grid-cols-2">
              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">
                  Workspace name
                </p>
                <p className="mt-2 text-base font-semibold text-slate-950">
                  {user.name}
                </p>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">
                  Role
                </p>
                <p className="mt-2 inline-flex items-center gap-2 text-base font-semibold text-slate-950">
                  <BadgeCheck size={16} className="text-emerald-600" />
                  {user.role}
                </p>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4 md:col-span-2">
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">
                  Email
                </p>
                <p className="mt-2 inline-flex items-center gap-2 text-base font-semibold text-slate-950">
                  <Mail size={16} className="text-slate-500" />
                  {user.email}
                </p>
              </div>
            </div>
          </section>

          <section className="rounded-[28px] border border-slate-200 bg-white p-6 shadow-sm">
            <div className="mb-5 flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-slate-100 text-slate-700">
                <CreditCard size={22} />
              </div>
              <div>
                <h2 className="text-lg font-semibold text-slate-950">
                  Billing & plan
                </h2>
                <p className="text-sm text-slate-500">
                  Subscription, payment status, and upgrade controls.
                </p>
              </div>
            </div>

            <div className="grid gap-4 md:grid-cols-2">
              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">
                  Current plan
                </p>
                <p className="mt-2 text-base font-semibold text-slate-950">
                  {user.plan}
                </p>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">
                  Billing status
                </p>
                <p className="mt-2 text-base font-semibold text-amber-700">
                  {user.billingStatus}
                </p>
              </div>
            </div>

            <div className="mt-5 flex flex-wrap gap-3">
              <button
                type="button"
                className="rounded-2xl bg-slate-950 px-5 py-3 text-sm font-medium text-white transition hover:bg-slate-800"
              >
                Upgrade plan
              </button>

              <button
                type="button"
                className="rounded-2xl border border-slate-200 bg-white px-5 py-3 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
              >
                Manage payment method
              </button>
            </div>
          </section>
        </div>

        <div className="space-y-6">
          <section className="rounded-[28px] border border-slate-200 bg-white p-6 shadow-sm">
            <div className="mb-5 flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-slate-100 text-slate-700">
                <ShieldCheck size={22} />
              </div>
              <div>
                <h2 className="text-lg font-semibold text-slate-950">
                  Security
                </h2>
                <p className="text-sm text-slate-500">
                  Core protection and account hardening controls.
                </p>
              </div>
            </div>

            <div className="space-y-3">
              <div className="flex items-center justify-between rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <div>
                  <p className="font-medium text-slate-950">Multi-factor authentication</p>
                  <p className="text-sm text-slate-500">Recommended for all admin accounts</p>
                </div>
                <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-700">
                  Enabled
                </span>
              </div>

              <div className="flex items-center justify-between rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <div>
                  <p className="font-medium text-slate-950">Session protection</p>
                  <p className="text-sm text-slate-500">Automatic suspicious session review</p>
                </div>
                <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-700">
                  Active
                </span>
              </div>

              <div className="flex items-center justify-between rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <div>
                  <p className="font-medium text-slate-950">Privacy controls</p>
                  <p className="text-sm text-slate-500">Manage sensitive data visibility</p>
                </div>
                <Link
                  href="/dashboard/privacy-controls"
                  className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
                >
                  Open
                </Link>
              </div>
            </div>
          </section>

          <section className="rounded-[28px] border border-slate-200 bg-white p-6 shadow-sm">
            <div className="mb-5 flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-slate-100 text-slate-700">
                <LockKeyhole size={22} />
              </div>
              <div>
                <h2 className="text-lg font-semibold text-slate-950">
                  System info
                </h2>
                <p className="text-sm text-slate-500">
                  Workspace version and platform state.
                </p>
              </div>
            </div>

            <div className="space-y-3">
              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">
                  App version
                </p>
                <p className="mt-2 text-base font-semibold text-slate-950">
                  {user.version}
                </p>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">
                  Protection status
                </p>
                <p className="mt-2 text-base font-semibold text-emerald-700">
                  Protected
                </p>
              </div>
            </div>
          </section>

          <section className="rounded-[28px] border border-rose-200 bg-rose-50 p-6 shadow-sm">
            <div className="flex items-start gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-white text-rose-600">
                <LogOut size={22} />
              </div>
              <div className="flex-1">
                <h2 className="text-lg font-semibold text-slate-950">
                  Sign out
                </h2>
                <p className="mt-1 text-sm text-slate-600">
                  End your current session on this device.
                </p>

                <button
                  type="button"
                  className="mt-4 rounded-2xl bg-rose-600 px-5 py-3 text-sm font-medium text-white transition hover:bg-rose-700"
                >
                  Logout
                </button>
              </div>
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}