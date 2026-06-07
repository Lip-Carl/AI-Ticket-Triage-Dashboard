import { RefreshCw, Rocket, Sparkles, Upload } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import {
  createTicket,
  cancelTriageJob,
  createPromptExperiment,
  createTriageJob,
  fetchAnalytics,
  fetchAuditLogs,
  fetchObservability,
  fetchPromptConfig,
  fetchPromptExperiments,
  fetchTickets,
  fetchTriageJobs,
  fetchTriageRuns,
  importTicketsAdvanced,
  retryFailedTriageJob,
  runTriage,
  updatePromptConfig,
  updateReview,
} from "./api";
import { AuditLogPanel } from "./components/AuditLogPanel";
import { AnalyticsPanel } from "./components/AnalyticsPanel";
import { CreateTicketPanel } from "./components/CreateTicketPanel";
import { KpiStrip } from "./components/KpiStrip";
import { ObservabilityPanel } from "./components/ObservabilityPanel";
import { PromptPanel } from "./components/PromptPanel";
import { PromptExperimentPanel } from "./components/PromptExperimentPanel";
import { RoleSwitcher } from "./components/RoleSwitcher";
import { TicketDetailPanel } from "./components/TicketDetailPanel";
import { TicketTable } from "./components/TicketTable";
import { TriageJobsPanel } from "./components/TriageJobsPanel";
import { TriageRunsPanel } from "./components/TriageRunsPanel";
import {
  assignedTeams,
  categories,
  priorities,
  statuses,
  type Analytics,
  type DemoRole,
  type Observability,
  type PromptConfig,
  type PromptExperiment,
  type ReviewAuditLog,
  type Ticket,
  type TicketCreatePayload,
  type TicketFilters,
  type TicketReviewPayload,
  type TriageJob,
  type TriageRun,
} from "./types";

function App() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [observability, setObservability] = useState<Observability | null>(null);
  const [prompt, setPrompt] = useState<PromptConfig | null>(null);
  const [runs, setRuns] = useState<TriageRun[]>([]);
  const [jobs, setJobs] = useState<TriageJob[]>([]);
  const [experiments, setExperiments] = useState<PromptExperiment[]>([]);
  const [auditLogs, setAuditLogs] = useState<ReviewAuditLog[]>([]);
  const [role, setRole] = useState<DemoRole>(() => (localStorage.getItem("demoRole") as DemoRole | null) ?? "Admin");
  const [dryRunImport, setDryRunImport] = useState(false);
  const [idempotencyKey, setIdempotencyKey] = useState("demo-import");
  const [filters, setFilters] = useState<TicketFilters>({
    limit: 50,
    offset: 0,
    sort_by: "created_at",
    sort_dir: "desc",
  });
  const [totalTickets, setTotalTickets] = useState(0);
  const [selectedTicketId, setSelectedTicketId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [working, setWorking] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const selectedTicket = useMemo(
    () => tickets.find((ticket) => ticket.ticket_id === selectedTicketId) ?? tickets[0] ?? null,
    [selectedTicketId, tickets],
  );

  useEffect(() => {
    if (!selectedTicketId && tickets[0]) {
      setSelectedTicketId(tickets[0].ticket_id);
    }
  }, [selectedTicketId, tickets]);

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [ticketResponse, analyticsResponse, promptResponse] = await Promise.all([
        fetchTickets(filters),
        fetchAnalytics(),
        fetchPromptConfig(),
      ]);
      setTickets(ticketResponse.items);
      setTotalTickets(ticketResponse.total);
      setAnalytics(analyticsResponse);
      setPrompt(promptResponse);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load dashboard");
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    localStorage.setItem("demoRole", role);
  }, [role]);

  useEffect(() => {
    void loadDashboard();
  }, [loadDashboard]);

  useEffect(() => {
    async function loadOps() {
      try {
        const [runRows, jobRows, observabilityResponse, experimentRows] = await Promise.all([
          fetchTriageRuns(),
          fetchTriageJobs(),
          fetchObservability(),
          fetchPromptExperiments(),
        ]);
        setRuns(runRows);
        setJobs(jobRows);
        setObservability(observabilityResponse);
        setExperiments(experimentRows);
      } catch {
        setRuns([]);
        setJobs([]);
      }
    }
    void loadOps();
  }, [message]);

  useEffect(() => {
    async function loadAuditLogs() {
      if (!selectedTicket?.ticket_id) {
        setAuditLogs([]);
        return;
      }
      try {
        setAuditLogs(await fetchAuditLogs(selectedTicket.ticket_id));
      } catch {
        setAuditLogs([]);
      }
    }
    void loadAuditLogs();
  }, [selectedTicket?.ticket_id, message]);

  async function handleImport(file: File) {
    setWorking(true);
    setError(null);
    try {
      const result = await importTicketsAdvanced(file, { dryRun: dryRunImport, idempotencyKey });
      setMessage(
        `${result.dry_run ? "Dry run checked" : "Imported"} ${result.imported} tickets, skipped ${result.skipped}. Batch ${result.batch_id}.`,
      );
      await loadDashboard();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Import failed");
    } finally {
      setWorking(false);
    }
  }

  async function handleCreate(payload: TicketCreatePayload) {
    setWorking(true);
    setError(null);
    try {
      const ticket = await createTicket(payload);
      setSelectedTicketId(ticket.ticket_id);
      setMessage(`Created ${ticket.ticket_id}.`);
      await loadDashboard();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Create failed");
    } finally {
      setWorking(false);
    }
  }

  async function handleRunTriage(ticketId?: string) {
    setWorking(true);
    setError(null);
    try {
      const result = await runTriage(ticketId ? [ticketId] : undefined);
      setMessage(`Triaged ${result.processed} tickets.`);
      await loadDashboard();
      setRuns(await fetchTriageRuns());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Triage failed");
    } finally {
      setWorking(false);
    }
  }

  async function handleCreateAsyncJob(ticketId?: string) {
    setWorking(true);
    setError(null);
    try {
      const job = await createTriageJob(ticketId ? [ticketId] : undefined);
      setMessage(`Queued async job ${job.job_id}.`);
      setJobs(await fetchTriageJobs());
      await loadDashboard();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Async triage job failed");
    } finally {
      setWorking(false);
    }
  }

  async function handleSaveReview(ticketId: string, payload: TicketReviewPayload) {
    setWorking(true);
    setError(null);
    try {
      const updated = await updateReview(ticketId, payload);
      setTickets((current) => current.map((ticket) => (ticket.ticket_id === updated.ticket_id ? updated : ticket)));
      setMessage(`Saved review for ${updated.ticket_id}.`);
      const analyticsResponse = await fetchAnalytics();
      setAnalytics(analyticsResponse);
      setAuditLogs(await fetchAuditLogs(updated.ticket_id));
      setObservability(await fetchObservability());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Review update failed");
    } finally {
      setWorking(false);
    }
  }

  async function handleCancelJob(jobId: string) {
    await cancelTriageJob(jobId);
    setJobs(await fetchTriageJobs());
    setMessage(`Cancel requested for ${jobId}.`);
  }

  async function handleRetryFailedJob(jobId: string) {
    const job = await retryFailedTriageJob(jobId);
    setMessage(`Queued retry job ${job.job_id}.`);
    setJobs(await fetchTriageJobs());
  }

  async function handlePromptExperiment(payload: {
    name: string;
    candidate_version: string;
    candidate_template: string;
    sample_size: number;
  }) {
    setWorking(true);
    setError(null);
    try {
      const experiment = await createPromptExperiment(payload);
      setExperiments(await fetchPromptExperiments());
      setPrompt(await fetchPromptConfig());
      setMessage(`Prompt experiment ${experiment.experiment_id} recorded.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Prompt experiment failed");
    } finally {
      setWorking(false);
    }
  }

  async function handleSavePrompt(payload: { version: string; template: string }) {
    setWorking(true);
    setError(null);
    try {
      const updated = await updatePromptConfig(payload);
      setPrompt(updated);
      setMessage(`Activated prompt ${updated.version}.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Prompt update failed");
    } finally {
      setWorking(false);
    }
  }

  function updateFilters(next: Partial<TicketFilters>) {
    setFilters((current) => ({ ...current, ...next, offset: next.offset ?? 0 }));
  }

  const currentPage = Math.floor((filters.offset ?? 0) / (filters.limit ?? 50)) + 1;
  const pageCount = Math.max(1, Math.ceil(totalTickets / (filters.limit ?? 50)));

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <span className="eyebrow">Internal Ops</span>
          <h1>AI Ticket Triage Dashboard</h1>
          <p>{prompt ? `Prompt ${prompt.version} · ${prompt.is_active ? "active" : "inactive"}` : "Prompt config loading"}</p>
        </div>
        <div className="topbar-actions">
          <RoleSwitcher role={role} onChange={setRole} />
          <input
            ref={fileInputRef}
            className="hidden-input"
            data-testid="csv-file-input"
            type="file"
            accept=".csv,text/csv"
            onChange={(event) => {
              const file = event.target.files?.[0];
              if (file) {
                void handleImport(file);
                event.currentTarget.value = "";
              }
            }}
          />
          <button className="secondary-button" type="button" disabled={working} onClick={() => fileInputRef.current?.click()}>
            <Upload size={18} aria-hidden="true" />
            Import CSV
          </button>
          <label className="inline-check">
            <input data-testid="dry-run-import" type="checkbox" checked={dryRunImport} onChange={(event) => setDryRunImport(event.target.checked)} />
            Dry run
          </label>
          <input
            className="idempotency-input"
            data-testid="idempotency-key"
            value={idempotencyKey}
            onChange={(event) => setIdempotencyKey(event.target.value)}
            placeholder="Idempotency key"
          />
          <button className="secondary-button" type="button" disabled={loading} onClick={() => void loadDashboard()}>
            <RefreshCw size={18} aria-hidden="true" />
            Refresh
          </button>
          <button className="primary-button" type="button" disabled={working} onClick={() => void handleRunTriage()}>
            <Sparkles size={18} aria-hidden="true" />
            Run Triage
          </button>
          <button className="primary-button" data-testid="async-job-button" type="button" disabled={working} onClick={() => void handleCreateAsyncJob()}>
            <Rocket size={18} aria-hidden="true" />
            Async Job
          </button>
        </div>
      </header>

      <KpiStrip analytics={analytics} />

      {error ? <div className="alert error">{error}</div> : null}
      {message ? <div className="alert success">{message}</div> : null}

      <section className="workspace">
        <div className="queue-column">
          <section className="filter-band" aria-label="Filters">
            <select value={filters.status ?? ""} onChange={(event) => setFilters({ ...filters, status: event.target.value as TicketFilters["status"] })}>
              <option value="">All statuses</option>
              {statuses.map((status) => <option key={status} value={status}>{status}</option>)}
            </select>
            <select value={filters.priority ?? ""} onChange={(event) => setFilters({ ...filters, priority: event.target.value as TicketFilters["priority"] })}>
              <option value="">All priorities</option>
              {priorities.map((priority) => <option key={priority} value={priority}>{priority}</option>)}
            </select>
            <select value={filters.category ?? ""} onChange={(event) => setFilters({ ...filters, category: event.target.value as TicketFilters["category"] })}>
              <option value="">All categories</option>
              {categories.map((category) => <option key={category} value={category}>{category.replaceAll("_", " ")}</option>)}
            </select>
            <select value={filters.assigned_team ?? ""} onChange={(event) => setFilters({ ...filters, assigned_team: event.target.value as TicketFilters["assigned_team"] })}>
              <option value="">All teams</option>
              {assignedTeams.map((team) => <option key={team} value={team}>{team}</option>)}
            </select>
            <input
              className="search-input"
              placeholder="Search tickets"
              value={filters.search ?? ""}
              onChange={(event) => updateFilters({ search: event.target.value })}
            />
            <select value={filters.sort_by ?? "created_at"} onChange={(event) => updateFilters({ sort_by: event.target.value as TicketFilters["sort_by"] })}>
              <option value="created_at">Newest</option>
              <option value="priority">Priority</option>
              <option value="confidence_score">Confidence</option>
              <option value="status">Status</option>
              <option value="category">Category</option>
              <option value="assigned_team">Team</option>
            </select>
            <select value={filters.sort_dir ?? "desc"} onChange={(event) => updateFilters({ sort_dir: event.target.value as TicketFilters["sort_dir"] })}>
              <option value="desc">Desc</option>
              <option value="asc">Asc</option>
            </select>
          </section>

          <TicketTable
            tickets={tickets}
            selectedTicketId={selectedTicket?.ticket_id ?? null}
            loading={loading}
            onSelect={setSelectedTicketId}
          />
          <div className="pagination">
            <span>{totalTickets} tickets · page {currentPage} of {pageCount}</span>
            <div>
              <button
                className="secondary-button"
                type="button"
                disabled={(filters.offset ?? 0) === 0 || loading}
                onClick={() => setFilters((current) => ({ ...current, offset: Math.max(0, (current.offset ?? 0) - (current.limit ?? 50)) }))}
              >
                Previous
              </button>
              <button
                className="secondary-button"
                type="button"
                disabled={currentPage >= pageCount || loading}
                onClick={() => setFilters((current) => ({ ...current, offset: (current.offset ?? 0) + (current.limit ?? 50) }))}
              >
                Next
              </button>
            </div>
          </div>
        </div>

        <TicketDetailPanel
          ticket={selectedTicket}
          saving={working}
          triaging={working}
          onSave={handleSaveReview}
          onTriage={handleRunTriage}
        />

        <div className="side-column">
          <CreateTicketPanel creating={working} onCreate={handleCreate} />
          <TriageJobsPanel jobs={jobs} onCancel={handleCancelJob} onRetryFailed={handleRetryFailedJob} />
          <ObservabilityPanel observability={observability} />
          <TriageRunsPanel runs={runs} />
          <PromptPanel prompt={prompt} saving={working} onSave={handleSavePrompt} />
          <PromptExperimentPanel experiments={experiments} running={working} onRun={handlePromptExperiment} />
          <AuditLogPanel logs={auditLogs} />
          <AnalyticsPanel analytics={analytics} />
        </div>
      </section>
    </main>
  );
}

export default App;
