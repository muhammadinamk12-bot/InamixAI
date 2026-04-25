"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { apiRequest } from "@/lib/api";
import { setToken } from "@/lib/auth";

export default function SignupPage() {
  const router = useRouter();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [workspace, setWorkspace] = useState("");
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setLoading(true);
    setErrorMessage("");

    try {
      const data = await apiRequest("/api/v1/auth/signup", {
        method: "POST",
        body: JSON.stringify({
          full_name: fullName,
          email,
          password,
          phone,
        }),
      });

      if (data?.access_token) {
        setToken(data.access_token);
        router.push("/dashboard");
        return;
      }

      setErrorMessage("Signup failed");
    } catch (error) {
      console.error(error);

      if (error instanceof Error) {
        try {
          const parsed = JSON.parse(error.message);
          setErrorMessage(parsed.detail || "Signup failed");
        } catch {
          setErrorMessage(error.message || "Signup failed");
        }
      } else {
        setErrorMessage("Signup failed");
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-white">
      <div className="mx-auto flex min-h-screen max-w-7xl flex-col lg:grid lg:grid-cols-2">
        <section className="flex items-center px-6 py-16 lg:px-12">
          <div className="w-full max-w-lg">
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
                Create your protection account
              </h1>
              <p className="text-base leading-7 text-slate-600">
                Start with your core identity surfaces, activate prevention, and
                move into a safer digital posture.
              </p>
            </div>

            <form
              className="mt-10 grid gap-5 sm:grid-cols-2"
              onSubmit={handleSubmit}
            >
              <div className="space-y-2 sm:col-span-2">
                <label
                  htmlFor="fullName"
                  className="text-sm font-medium text-slate-700"
                >
                  Full name
                </label>
                <input
                  id="fullName"
                  type="text"
                  placeholder="Muhammad Inam"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-slate-400"
                />
              </div>

              <div className="space-y-2 sm:col-span-2">
                <label
                  htmlFor="email"
                  className="text-sm font-medium text-slate-700"
                >
                  Email address
                </label>
                <input
                  id="email"
                  type="email"
                  placeholder="test@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-slate-400"
                />
              </div>

              <div className="space-y-2 sm:col-span-2">
                <label
                  htmlFor="phone"
                  className="text-sm font-medium text-slate-700"
                >
                  Phone number
                </label>
                <input
                  id="phone"
                  type="text"
                  placeholder="03000000000"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-slate-400"
                />
              </div>

              <div className="space-y-2 sm:col-span-2">
                <label
                  htmlFor="password"
                  className="text-sm font-medium text-slate-700"
                >
                  Password
                </label>
                <input
                  id="password"
                  type="password"
                  placeholder="Create a strong password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-slate-400"
                />
              </div>

              <div className="space-y-2 sm:col-span-2">
                <label
                  htmlFor="workspace"
                  className="text-sm font-medium text-slate-700"
                >
                  Workspace name
                </label>
                <input
                  id="workspace"
                  type="text"
                  placeholder="Personal identity workspace"
                  value={workspace}
                  onChange={(e) => setWorkspace(e.target.value)}
                  className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-slate-400"
                />
              </div>

              {errorMessage ? (
                <div className="sm:col-span-2 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                  {errorMessage}
                </div>
              ) : null}

              <div className="sm:col-span-2">
                <button
                  type="submit"
                  disabled={loading}
                  className="inline-flex w-full items-center justify-center rounded-2xl bg-slate-950 px-6 py-3 text-sm font-medium text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {loading ? "Creating account..." : "Create account"}
                </button>
              </div>
            </form>

            <p className="mt-6 text-sm text-slate-600">
              Already have an account?{" "}
              <Link
                href="/login"
                className="font-medium text-slate-950 transition hover:text-slate-700"
              >
                Log in
              </Link>
            </p>
          </div>
        </section>

        <section className="hidden border-l border-slate-200 bg-slate-50 lg:flex lg:items-center lg:px-12 lg:py-16">
          <div className="w-full max-w-xl">
            <p className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-500">
              What you unlock
            </p>
            <h2 className="mt-4 text-4xl font-semibold tracking-tight text-slate-950">
              One identity protection layer across your digital exposure.
            </h2>
            <p className="mt-5 text-lg leading-8 text-slate-600">
              Create an account to connect identity surfaces, run your first
              prevention scan, and start building a safer digital profile.
            </p>

            <div className="mt-10 space-y-4">
              {[
                "Connect email, phone, and key identity surfaces",
                "Surface risky exposure and misuse signals",
                "Get guided prevention actions",
                "Move from alerts to real protection workflows",
              ].map((item) => (
                <div
                  key={item}
                  className="rounded-[1.5rem] border border-slate-200 bg-white p-5 text-sm font-medium text-slate-700"
                >
                  {item}
                </div>
              ))}
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}