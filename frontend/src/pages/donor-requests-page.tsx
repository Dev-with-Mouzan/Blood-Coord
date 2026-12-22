import { useCallback, useEffect, useState } from "react";
import type { ReactNode } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "@/components/auth/auth-context";
import { AuthGate } from "@/components/auth/auth-gate";
import { DonorNavbar } from "@/components/ui/donor-navbar";
import { requestsApi } from "@/lib/requests";
import type { DonorRequest, DonorProfile } from "@/types";
import {
  ArrowRight,
  Check,
  ChatCircleDots,
  Clock,
  Drop,
  MapPin,
  User,
  X,
} from "@phosphor-icons/react";

export default function DonorRequestsPage() {
  const { user } = useAuth();
  const donor = user && "blood_group" in user ? (user as DonorProfile) : null;
  const [refreshKey, setRefreshKey] = useState(0);

  return (
    <AuthGate>
      <div className="min-h-[100dvh] bg-bone-50 text-ink-900">
        <DonorNavbar />

        <main className="container-shell pb-16 pt-24 md:pb-20 md:pt-28">
          {donor && (
            <div className="space-y-8">
              <header className="relative isolate overflow-hidden rounded-[2rem] bg-ink-950 px-6 py-8 text-bone-50 md:px-10 md:py-10">
                <div className="pointer-events-none absolute inset-0" aria-hidden="true">
                  <div className="absolute inset-0 bg-[radial-gradient(62%_90%_at_85%_15%,rgba(163,42,42,0.36),transparent_70%)]" />
                  <div className="grid-dots absolute inset-0 opacity-[0.1] [mask-image:radial-gradient(85%_80%_at_50%_50%,black,transparent)]" />
                </div>

                <div className="relative flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
                  <div>
                    <span className="inline-flex items-center gap-2 rounded-full border border-bone-50/15 bg-bone-50/10 px-3.5 py-1.5 text-[11px] font-semibold uppercase tracking-[0.16em] text-bone-200 backdrop-blur-md">
                      <span className="size-1.5 rounded-full bg-blood-400" aria-hidden="true" />
                      Donor response desk
                    </span>
                    <h1 className="mt-5 font-display text-3xl font-bold leading-[1.06] tracking-tight text-bone-50 sm:text-4xl md:text-5xl">
                      Blood requests
                    </h1>
                    <p className="mt-3 max-w-[54ch] text-sm leading-relaxed text-bone-200/75 md:text-base">
                      Manage incoming requests and chat with accepted requesters.
                    </p>
                  </div>

                  <Link
                    to="/search"
                    className="group inline-flex shrink-0 items-center justify-center gap-2 rounded-full border border-bone-50/20 bg-bone-50/10 px-6 py-3.5 text-sm font-semibold text-bone-50 backdrop-blur-md transition-colors hover:border-bone-50/35 hover:bg-bone-50/15"
                  >
                    Browse open matches
                    <ArrowRight size={17} weight="bold" className="transition-transform group-hover:translate-x-0.5" />
                  </Link>
                </div>
              </header>

              <IncomingRequestsList onResponded={() => setRefreshKey((k) => k + 1)} />
              <AcceptedRequestsList refreshKey={refreshKey} />
            </div>
          )}
        </main>
      </div>
    </AuthGate>
  );
}

function SectionHeading({
  step,
  title,
  description,
  count,
}: {
  step: string;
  title: string;
  description: string;
  count?: number;
}) {
  return (
    <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
      <div>
        <span className="font-mono text-xs font-semibold tracking-widest text-blood-600">
          {step}
        </span>
        <h2 className="mt-1 font-display text-2xl font-bold tracking-tight text-ink-950">
          {title}
        </h2>
        <p className="mt-1 text-sm text-ink-500">{description}</p>
      </div>
      {count !== undefined && (
        <span className="rounded-full border border-ink-900/10 bg-bone-100 px-3 py-1 text-xs font-semibold text-ink-600">
          {count} {count === 1 ? "request" : "requests"}
        </span>
      )}
    </div>
  );
}

const urgencyStyles: Record<string, { badge: string; dot: string }> = {
  CRITICAL: {
    badge: "border-blood-600/25 bg-blood-100 text-blood-700",
    dot: "bg-blood-600",
  },
  URGENT: {
    badge: "border-blood-500/20 bg-blood-50 text-blood-600",
    dot: "bg-blood-400",
  },
  NORMAL: {
    badge: "border-emerald-600/20 bg-emerald-50 text-emerald-700",
    dot: "bg-emerald-600",
  },
};

function UrgencyBadge({ urgency }: { urgency: string }) {
  const label = urgency.charAt(0) + urgency.slice(1).toLowerCase();
  const { badge, dot } = urgencyStyles[urgency] ?? urgencyStyles.NORMAL;

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold ${badge}`}>
      <span className={`h-1.5 w-1.5 rounded-full ${dot}`} aria-hidden="true" />
      {label}
    </span>
  );
}

function RequestCardSkeleton() {
  return (
    <div className="animate-pulse rounded-[1.25rem] border border-ink-900/10 bg-bone-50 p-5 md:p-6">
      <div className="flex items-center gap-3 border-b border-ink-900/10 pb-4">
        <div className="h-6 w-16 rounded-full bg-blood-100" />
        <div className="h-6 w-20 rounded-full bg-ink-900/5" />
      </div>
      <div className="mt-4 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div className="space-y-2.5">
          <div className="h-5 w-44 rounded bg-ink-900/10" />
          <div className="h-3.5 w-64 rounded bg-ink-900/5" />
        </div>
        <div className="flex gap-2">
          <div className="h-9 w-24 rounded-full bg-ink-900/10" />
          <div className="h-9 w-24 rounded-full bg-ink-900/5" />
        </div>
      </div>
    </div>
  );
}

function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 rounded-[1.25rem] border border-dashed border-ink-900/15 bg-bone-50 px-6 py-12 text-center">
      <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-blood-50 text-blood-600">
        <Drop size={22} weight="duotone" />
      </span>
      <p className="font-display text-base font-semibold text-ink-950">{title}</p>
      <p className="max-w-sm text-sm text-ink-500">{description}</p>
      {action}
    </div>
  );
}

function IncomingRequestsList({ onResponded }: { onResponded: () => void }) {
  const [requests, setRequests] = useState<DonorRequest[]>([]);
  const [loading, setLoading] = useState(true);
  const [acceptingId, setAcceptingId] = useState<string | null>(null);
  const [rejectingId, setRejectingId] = useState<string | null>(null);

  const load = useCallback(async (signal?: AbortSignal) => {
    try {
      setRequests(await requestsApi.listIncoming(signal));
    } catch {
      setRequests([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    load(controller.signal);
    return () => controller.abort();
  }, [load]);

  async function handleAccept(publicId: string) {
    setAcceptingId(publicId);
    try {
      await requestsApi.acceptRequest(publicId);
      await load();
      onResponded();
    } catch {
      // handle silently
    } finally {
      setAcceptingId(null);
    }
  }

  async function handleReject(publicId: string) {
    setRejectingId(publicId);
    try {
      await requestsApi.rejectRequest(publicId);
      load();
    } catch {
      // handle silently
    } finally {
      setRejectingId(null);
    }
  }

  return (
    <section>
      <SectionHeading
        step="01 / Incoming"
        title="Incoming requests"
        description="Requesters waiting for your response"
        count={loading ? undefined : requests.length}
      />
      <div className="grid gap-4">
        {loading ? (
          <>
            <RequestCardSkeleton />
            <RequestCardSkeleton />
          </>
        ) : requests.length === 0 ? (
          <EmptyState
            title="No incoming requests"
            description="You're all caught up. New matches will show up here as soon as they arrive."
            action={
              <Link
                to="/search"
                className="mt-1 inline-flex items-center gap-2 rounded-full bg-blood-600 px-5 py-2.5 text-sm font-semibold text-white shadow-[inset_0_1px_0_rgba(255,255,255,0.25)] transition-colors hover:bg-blood-500"
              >
                Browse open matches
                <ArrowRight size={15} weight="bold" />
              </Link>
            }
          />
        ) : (
          requests.map((req) => {
            const busy = acceptingId === req.public_id || rejectingId === req.public_id;
            return (
              <article
                key={req.public_id}
                className="rounded-[1.25rem] border border-ink-900/10 bg-bone-50 p-5 transition-colors hover:border-blood-600/30 md:p-6"
              >
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-ink-900/10 pb-4">
                  <div className="flex flex-wrap items-center gap-2.5">
                    <span className="inline-flex items-center gap-1.5 rounded-full bg-blood-100 px-3 py-1 text-xs font-semibold text-blood-700">
                      <Drop size={13} weight="fill" />
                      {req.blood_type}
                    </span>
                    <UrgencyBadge urgency={req.urgency} />
                  </div>
                  <time className="inline-flex items-center gap-1.5 text-[11px] uppercase tracking-[0.12em] text-ink-400">
                    <Clock size={13} />
                    {getTimeAgo(req.created_at)}
                  </time>
                </div>

                <div className="mt-4 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
                  <div className="min-w-0">
                    <h3 className="font-display text-lg font-semibold tracking-tight text-ink-950">
                      {req.hospital}
                    </h3>
                    <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1.5 text-sm text-ink-600">
                      <span className="inline-flex items-center gap-1.5">
                        <MapPin size={15} className="shrink-0 text-blood-600" />
                        {req.address}
                      </span>
                      <span className="inline-flex items-center gap-1.5">
                        <Drop size={15} className="shrink-0 text-blood-600" />
                        {req.units_needed} {req.units_needed === 1 ? "unit" : "units"}
                      </span>
                      {req.requester_name && (
                        <span className="inline-flex items-center gap-1.5">
                          <User size={15} className="shrink-0 text-ink-400" />
                          {req.requester_name}
                        </span>
                      )}
                    </div>
                  </div>

                  <div className="flex shrink-0 items-center gap-2">
                    <button
                      type="button"
                      onClick={() => handleAccept(req.public_id)}
                      disabled={busy}
                      className="inline-flex items-center gap-1.5 rounded-full bg-blood-600 px-4 py-2.5 text-xs font-semibold text-white shadow-[inset_0_1px_0_rgba(255,255,255,0.25)] transition-colors hover:bg-blood-500 disabled:cursor-not-allowed disabled:opacity-50"
                    >
                      {acceptingId === req.public_id ? (
                        <span className="h-3 w-3 animate-spin rounded-full border-2 border-white/30 border-t-white" />
                      ) : (
                        <Check size={14} weight="bold" />
                      )}
                      Accept
                    </button>
                    <button
                      type="button"
                      onClick={() => handleReject(req.public_id)}
                      disabled={busy}
                      className="inline-flex items-center gap-1.5 rounded-full border border-ink-900/15 px-4 py-2.5 text-xs font-semibold text-ink-600 transition-colors hover:border-ink-900/30 hover:bg-ink-900/5 disabled:cursor-not-allowed disabled:opacity-50"
                    >
                      {rejectingId === req.public_id ? (
                        <span className="h-3 w-3 animate-spin rounded-full border-2 border-ink-400/30 border-t-ink-600" />
                      ) : (
                        <X size={14} weight="bold" />
                      )}
                      Reject
                    </button>
                  </div>
                </div>
              </article>
            );
          })
        )}
      </div>
    </section>
  );
}

function AcceptedRequestsList({ refreshKey }: { refreshKey: number }) {
  const navigate = useNavigate();
  const [requests, setRequests] = useState<DonorRequest[]>([]);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async (signal?: AbortSignal) => {
    try {
      setRequests(await requestsApi.listAccepted(signal));
    } catch {
      setRequests([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    load(controller.signal);
    return () => controller.abort();
  }, [load, refreshKey]);

  return (
    <section>
      <SectionHeading
        step="02 / Pending Discussions"
        title="Active donation sessions"
        description="Requesters you are currently talking with to coordinate whether and when to donate"
        count={loading ? undefined : requests.length}
      />
      <div className="grid gap-4">
        {loading ? (
          <RequestCardSkeleton />
        ) : requests.length === 0 ? (
          <EmptyState
            title="No accepted requests yet"
            description="When you accept an incoming request, it moves here so you can coordinate privately."
          />
        ) : (
          requests.map((req) => (
            <article
              key={req.public_id}
              className="rounded-[1.25rem] border border-ink-900/10 bg-bone-50 p-5 transition-colors hover:border-blood-600/30 md:p-6"
            >
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-ink-900/10 pb-4">
                <span className="inline-flex items-center gap-1.5 rounded-full bg-blood-100 px-3 py-1 text-xs font-semibold text-blood-700">
                  <Drop size={13} weight="fill" />
                  {req.blood_type}
                </span>
                <time className="inline-flex items-center gap-1.5 text-[11px] uppercase tracking-[0.12em] text-ink-400">
                  <Clock size={13} />
                  {getTimeAgo(req.created_at)}
                </time>
              </div>

              <div className="mt-4 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
                <div className="min-w-0">
                  <h3 className="font-display text-lg font-semibold tracking-tight text-ink-950">
                    {req.hospital}
                  </h3>
                  <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1.5 text-sm text-ink-600">
                    <span className="inline-flex items-center gap-1.5">
                      <MapPin size={15} className="shrink-0 text-blood-600" />
                      {req.address}
                    </span>
                    <span className="inline-flex items-center gap-1.5">
                      <Drop size={15} className="shrink-0 text-blood-600" />
                      {req.units_needed} {req.units_needed === 1 ? "unit" : "units"}
                    </span>
                    {req.requester_name && (
                      <span className="inline-flex items-center gap-1.5">
                        <User size={15} className="shrink-0 text-ink-400" />
                        {req.requester_name}
                      </span>
                    )}
                  </div>
                </div>

                <button
                  type="button"
                  onClick={() => navigate(`/chat/${req.blood_request_public_id}`)}
                  className="inline-flex shrink-0 items-center gap-1.5 rounded-full bg-ink-950 px-4 py-2.5 text-xs font-semibold text-bone-50 transition-colors hover:bg-blood-600"
                >
                  <ChatCircleDots size={15} />
                  Chat
                </button>
              </div>
            </article>
          ))
        )}
      </div>
    </section>
  );
}

function getTimeAgo(dateStr: string): string {
  const date = new Date(dateStr);
  const seconds = Math.floor((Date.now() - date.getTime()) / 1000);
  if (seconds < 60) return "Just now";
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${days}d ago`;
  return date.toLocaleDateString();
}
