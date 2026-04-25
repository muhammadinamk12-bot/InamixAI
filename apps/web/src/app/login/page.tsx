"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { apiRequest } from "@/lib/api";
import { setToken } from "@/lib/auth";

export default function LoginPage() {
  const router = useRouter();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setLoading(true);

    try {
      const data = await apiRequest("/api/v1/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email,
          password,
        }),
      });

      if (data?.access_token) {
        setToken(data.access_token);
        router.push("/dashboard");
        return;
      }

      alert("Login failed");
    } catch (error) {
      console.error(error);
      alert("Login failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-slate-50">
      <div className="mx-auto flex min-h-screen max-w-7xl flex-col lg:grid lg:grid-cols-2">
        <section className="flex items-center px-6 py-16 lg:px-12">
          <div className="w-full max-w-md">
            <Link
              href="/"
              className="text-sm font-medium text-slate-500 transition hover:text-slate-900"
            >
              ← Back to home
            </Link>

            <div className="mt-8 space-y-3">
              <p className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-500">
                InamixAI
              </p>
              <h1 className="text-4xl font-semibold tracking-tight text-slate-950">
                Log in to your protection workspace
              </h1>
              <p className="text-base leading-7 text-slate-600">
                Access your identity prevention dashboard, active investigations,
                risk alerts, and response workflows.
              </p>
            </div>

            <form className="mt-10 space-y-5" onSubmit={handleSubmit}>
              <div className="space-y-2">
                <label
                  htmlFor="email"
                  className="text-sm font-medium text-slate-700"
                >
                  Email address
                </label>
                <input
                  id="email"
                  type="email"
                  placeholder="you@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-slate-400"
                />
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <label
                    htmlFor="password"
                    className="text-sm font-medium text-slate-700"
                  >
                    Password
                  </label>
                  <Link
                    href="/forgot-password"
                    className="text-sm font-medium text-slate-500 transition hover:text-slate-900"
                  >
                    Forgot password?
                  </Link>
                </div>
                <input
                  id="password"
                  type="password"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-slate-400"
                />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="inline-flex w-full items-center justify-center rounded-2xl bg-slate-950 px-6 py-3 text-sm font-medium text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading ? "Logging in..." : "Log in"}
              </button>
            </form>

            <p className="mt-6 text-sm text-slate-600">
              New to InamixAI?{" "}
              <Link
                href="/signup"
                className="font-medium text-slate-950 transition hover:text-slate-700"
              >
                Create an account
              </Link>
            </p>
          </div>
        </section>

        <section className="hidden bg-slate-950 lg:flex lg:items-center lg:px-12 lg:py-16">
          <div className="w-full max-w-xl text-white">
            <p className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-400">
              Prevention access
            </p>
            <h2 className="mt-4 text-4xl font-semibold tracking-tight">
              Step back into a cleaner, action-first protection layer.
            </h2>
            <p className="mt-5 text-lg leading-8 text-slate-300">
              Review critical identity signals, move through recommended actions,
              and manage your prevention workflow from one command surface.
            </p>

            <div className="mt-10 grid gap-4 sm:grid-cols-2">
              <div className="rounded-[1.5rem] border border-white/10 bg-white/5 p-5">
                <p className="text-sm text-slate-400">Critical alerts</p>
                <p className="mt-2 text-3xl font-semibold">12</p>
              </div>
              <div className="rounded-[1.5rem] border border-white/10 bg-white/5 p-5">
                <p className="text-sm text-slate-400">Prevention score</p>
                <p className="mt-2 text-3xl font-semibold">92%</p>
              </div>
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}