import Link from "next/link";
import {
  ArrowRight,
  Brain,
  Database,
  EyeOff,
  Fingerprint,
  Lock,
  Radar,
  ShieldCheck,
  Sparkles,
  Zap,
} from "lucide-react";

const features = [
  "Real-time identity risk scoring",
  "Device trust and session protection",
  "AI prevention decisions",
  "Automated protection actions",
  "Persistent security history",
  "Live attack simulation",
];

const steps = [
  {
    title: "Signal Detection",
    text: "Detects email breaches, device anomalies, risky sessions, and unusual identity behavior.",
    icon: Radar,
  },
  {
    title: "AI Decision Engine",
    text: "Understands risk, explains why it matters, and decides what action should happen next.",
    icon: Brain,
  },
  {
    title: "Automated Protection",
    text: "Trusts safe devices, blocks risky sessions, reduces exposure, and stores every action.",
    icon: ShieldCheck,
  },
];

export default function HomePage() {
  return (
    <main className="min-h-screen bg-[#050816] text-white">
      <nav className="border-b border-white/10 bg-[#050816]/80 backdrop-blur-xl">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl border border-cyan-400/30 bg-cyan-400/10 shadow-[0_0_40px_rgba(34,211,238,0.25)]">
              <Fingerprint className="h-6 w-6 text-cyan-300" />
            </div>
            <div>
              <p className="text-xl font-semibold tracking-tight">InamixAI</p>
              <p className="text-xs text-white/45">Prevention Engine</p>
            </div>
          </div>

          <div className="hidden items-center gap-6 text-sm text-white/60 md:flex">
            <a href="#how" className="hover:text-white">
              How it works
            </a>
            <a href="#product" className="hover:text-white">
              Product
            </a>
            <a href="#demo" className="hover:text-white">
              Demo
            </a>
          </div>

          <Link
            href="/login"
            className="rounded-2xl bg-cyan-400 px-5 py-3 text-sm font-semibold text-slate-950 transition hover:bg-cyan-300"
          >
            Get Started
          </Link>
        </div>
      </nav>

      <section className="relative overflow-hidden px-6 py-24">
        <div className="absolute left-1/2 top-0 h-[520px] w-[520px] -translate-x-1/2 rounded-full bg-cyan-500/20 blur-[140px]" />
        <div className="absolute right-10 top-32 h-[320px] w-[320px] rounded-full bg-violet-500/20 blur-[120px]" />
        <div className="absolute bottom-0 left-10 h-[260px] w-[260px] rounded-full bg-red-500/10 blur-[110px]" />

        <div className="relative mx-auto max-w-7xl">
          <div className="max-w-4xl">
            <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-cyan-400/20 bg-cyan-400/10 px-4 py-2 text-sm text-cyan-200">
              <Sparkles className="h-4 w-4" />
              Not monitoring. Prevention.
            </div>

            <h1 className="text-5xl font-semibold tracking-tight text-white md:text-7xl">
              Prevent identity fraud before it happens.
            </h1>

            <p className="mt-6 max-w-3xl text-lg leading-8 text-white/65">
              InamixAI detects early identity risk signals, makes intelligent
              decisions, and automatically protects users across devices,
              accounts, and exposed digital surfaces.
            </p>

            <div className="mt-10 flex flex-col gap-4 sm:flex-row">
              <Link
                href="/signup"
                className="inline-flex items-center justify-center gap-2 rounded-2xl bg-cyan-400 px-6 py-4 text-sm font-semibold text-slate-950 transition hover:bg-cyan-300"
              >
                Get Protected <ArrowRight className="h-4 w-4" />
              </Link>

              <Link
                href="/dashboard"
                className="inline-flex items-center justify-center rounded-2xl border border-white/10 bg-white/5 px-6 py-4 text-sm font-semibold text-white transition hover:bg-white/10"
              >
                See Demo
              </Link>
            </div>
          </div>

          <div className="mt-16 grid gap-5 md:grid-cols-3">
            {[
              ["Signals detected", "Email breach, device anomaly, risky login"],
              ["AI decision made", "Trust, block, review, or harden protection"],
              ["Protection executed", "Risk reduced and saved to history"],
            ].map(([title, text]) => (
              <div
                key={title}
                className="rounded-[28px] border border-white/10 bg-white/[0.04] p-6 backdrop-blur-xl"
              >
                <p className="text-sm uppercase tracking-[0.16em] text-cyan-300/70">
                  {title}
                </p>
                <p className="mt-3 text-lg font-semibold text-white">{text}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="px-6 py-20">
        <div className="mx-auto grid max-w-7xl gap-8 lg:grid-cols-2">
          <div className="rounded-[34px] border border-red-500/20 bg-red-500/10 p-8">
            <EyeOff className="h-9 w-9 text-red-300" />
            <h2 className="mt-5 text-3xl font-semibold">
              Identity fraud is detected too late.
            </h2>
            <p className="mt-4 leading-8 text-white/65">
              Most tools only alert users after damage has already started:
              account takeover, exposed credentials, suspicious sessions, and
              recovery abuse.
            </p>
          </div>

          <div className="rounded-[34px] border border-emerald-500/20 bg-emerald-500/10 p-8">
            <ShieldCheck className="h-9 w-9 text-emerald-300" />
            <h2 className="mt-5 text-3xl font-semibold">
              InamixAI acts before damage happens.
            </h2>
            <p className="mt-4 leading-8 text-white/65">
              It detects early signals, explains the risk, decides the right
              action, executes protection, and saves the event into persistent
              history.
            </p>
          </div>
        </div>
      </section>

      <section id="how" className="px-6 py-20">
        <div className="mx-auto max-w-7xl">
          <p className="text-sm uppercase tracking-[0.2em] text-cyan-300/70">
            How it works
          </p>
          <h2 className="mt-4 max-w-3xl text-4xl font-semibold tracking-tight">
            From signal to action in one prevention loop.
          </h2>

          <div className="mt-10 grid gap-6 md:grid-cols-3">
            {steps.map((step) => {
              const Icon = step.icon;
              return (
                <div
                  key={step.title}
                  className="rounded-[30px] border border-white/10 bg-[#0a1124] p-7"
                >
                  <Icon className="h-8 w-8 text-cyan-300" />
                  <h3 className="mt-5 text-xl font-semibold">{step.title}</h3>
                  <p className="mt-3 leading-7 text-white/60">{step.text}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      <section id="product" className="px-6 py-20">
        <div className="mx-auto max-w-7xl rounded-[36px] border border-white/10 bg-[#0a1124] p-8 md:p-10">
          <div className="grid gap-10 lg:grid-cols-[0.9fr_1.1fr]">
            <div>
              <p className="text-sm uppercase tracking-[0.2em] text-violet-300/70">
                Product
              </p>
              <h2 className="mt-4 text-4xl font-semibold tracking-tight">
                A security engine that remembers, decides, and acts.
              </h2>
              <p className="mt-5 leading-8 text-white/60">
                InamixAI combines persistent device state, saved alerts,
                audit-log timelines, AI decisions, and real breach signals into
                one prevention layer.
              </p>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              {features.map((feature) => (
                <div
                  key={feature}
                  className="rounded-2xl border border-white/10 bg-white/[0.04] p-4"
                >
                  <Lock className="h-5 w-5 text-cyan-300" />
                  <p className="mt-3 text-sm font-medium text-white">
                    {feature}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section id="demo" className="px-6 py-20">
        <div className="mx-auto max-w-7xl">
          <p className="text-sm uppercase tracking-[0.2em] text-cyan-300/70">
            Demo flow
          </p>
          <h2 className="mt-4 text-4xl font-semibold tracking-tight">
            Show the prevention engine working live.
          </h2>

          <div className="mt-10 grid gap-5">
            {[
              "Enter email → breach signal detected",
              "Alert created → AI explains identity risk",
              "Device flagged → suspicious behavior appears",
              "Trust device → risk drops and state is saved",
              "Timeline updates → full security history remains",
              "Live simulation → system reacts instantly",
            ].map((item, index) => (
              <div
                key={item}
                className="flex items-center gap-5 rounded-[24px] border border-white/10 bg-white/[0.04] p-5"
              >
                <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-cyan-400 text-sm font-bold text-slate-950">
                  {index + 1}
                </div>
                <p className="text-lg font-medium text-white">{item}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="px-6 py-20">
        <div className="mx-auto max-w-7xl rounded-[36px] border border-cyan-400/20 bg-gradient-to-br from-cyan-400/10 via-violet-500/10 to-red-500/10 p-10 text-center">
          <Zap className="mx-auto h-10 w-10 text-cyan-300" />
          <h2 className="mt-5 text-4xl font-semibold tracking-tight">
            Stop identity risk before it becomes damage.
          </h2>
          <p className="mx-auto mt-4 max-w-2xl leading-8 text-white/65">
            InamixAI is the prevention layer for digital identity protection.
            Built for early detection, intelligent decisions, and automatic
            protection.
          </p>

          <div className="mt-8 flex flex-col justify-center gap-4 sm:flex-row">
            <Link
              href="/signup"
              className="rounded-2xl bg-cyan-400 px-6 py-4 text-sm font-semibold text-slate-950 transition hover:bg-cyan-300"
            >
              Get Started
            </Link>
            <Link
              href="/dashboard"
              className="rounded-2xl border border-white/10 bg-white/5 px-6 py-4 text-sm font-semibold text-white transition hover:bg-white/10"
            >
              Open Demo
            </Link>
          </div>
        </div>
      </section>

      <footer className="border-t border-white/10 px-6 py-8">
        <div className="mx-auto flex max-w-7xl flex-col justify-between gap-4 text-sm text-white/45 md:flex-row">
          <p>© 2026 InamixAI. Prevention Engine for digital identity.</p>
          <p>Not monitoring. Prevention.</p>
        </div>
      </footer>
    </main>
  );
}