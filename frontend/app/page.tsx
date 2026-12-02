"use client";

import { useEffect, useState } from "react";

interface WorkflowRun {
  id: string;
  status: string;
  current_step: string;
  confidence_score: number | null;
  total_tokens: number;
  estimated_cost_usd: number;
  latency_ms: number;
  input_payload: { company_name?: string; domain?: string };
  final_output?: { icp_fit_summary?: string; tech_stack_signals?: string[] };
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function DashboardPage() {
  const [runs, setRuns] = useState<WorkflowRun[]>([]);
  const [companyName, setCompanyName] = useState("Almedia GmbH");
  const [domain, setDomain] = useState("almedia.co");
  const [submitting, setSubmitting] = useState(false);

  const fetchRuns = async () => {
    try {
      const res = await fetch(`${API_URL}/api/workflows`);
      if (res.ok) setRuns(await res.json());
    } catch {
      // ignore initial boot delay
    }
  };

  useEffect(() => {
    fetchRuns();
    const interval = setInterval(fetchRuns, 3000);
    return () => clearInterval(interval);
  }, []);

  const triggerRun = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const res = await fetch(`${API_URL}/api/workflows`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ company_name: companyName, domain }),
      });
      if (res.ok) {
        const created = await res.json();
        const es = new EventSource(`${API_URL}/api/workflows/${created.id}/stream`);
        es.onmessage = () => fetchRuns();
        es.onerror = () => es.close();
        await fetchRuns();
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleApproval = async (id: string, approved: boolean) => {
    await fetch(`${API_URL}/api/workflows/${id}/approve`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ approved }),
    });
    await fetchRuns();
  };

  return (
    <main style={{ maxWidth: 960, margin: "0 auto", padding: "2rem" }}>
      <h1 style={{ fontSize: "1.75rem", marginBottom: "0.25rem" }}>FlowGuard Agentic Workflow Engine</h1>
      <p style={{ color: "#9ca3af", marginBottom: "1.5rem" }}>
        Durable PydanticAI + MCP Enrichment Pipelines with Redis Checkpointing &amp; HITL Gates
      </p>

      <form onSubmit={triggerRun} style={{ display: "flex", gap: "0.75rem", marginBottom: "2rem" }}>
        <input
          value={companyName}
          onChange={(e) => setCompanyName(e.target.value)}
          placeholder="Company Name"
          style={{ padding: "0.6rem", borderRadius: 6, border: "1px solid #374151", background: "#111827", color: "#fff", flex: 1 }}
        />
        <input
          value={domain}
          onChange={(e) => setDomain(e.target.value)}
          placeholder="Domain"
          style={{ padding: "0.6rem", borderRadius: 6, border: "1px solid #374151", background: "#111827", color: "#fff", flex: 1 }}
        />
        <button
          type="submit"
          disabled={submitting}
          style={{ padding: "0.6rem 1.2rem", borderRadius: 6, background: "#2563eb", color: "#fff", border: "none", cursor: "pointer", fontWeight: 600 }}
        >
          {submitting ? "Dispatching..." : "Run Agent Pipeline"}
        </button>
      </form>

      <div style={{ display: "grid", gap: "1rem" }}>
        {runs.map((run) => (
          <div key={run.id} style={{ padding: "1rem", borderRadius: 8, background: "#111827", border: "1px solid #1f2937" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <strong>{run.input_payload.company_name} ({run.input_payload.domain})</strong>
              <span style={{ padding: "0.2rem 0.6rem", borderRadius: 999, fontSize: "0.8rem", background: "#1f2937" }}>
                {run.status} • {run.current_step}
              </span>
            </div>
            <div style={{ fontSize: "0.85rem", color: "#9ca3af", marginTop: "0.5rem" }}>
              Confidence: {run.confidence_score ?? "—"} | Tokens: {run.total_tokens} | Cost: ${run.estimated_cost_usd.toFixed(5)} | Latency: {run.latency_ms}ms
            </div>
            {run.final_output?.icp_fit_summary && (
              <p style={{ marginTop: "0.5rem", fontSize: "0.9rem" }}>{run.final_output.icp_fit_summary}</p>
            )}
            {run.status === "AWAITING_APPROVAL" && (
              <div style={{ display: "flex", gap: "0.5rem", marginTop: "0.75rem" }}>
                <button onClick={() => handleApproval(run.id, true)} style={{ padding: "0.4rem 0.8rem", background: "#059669", color: "#fff", border: "none", borderRadius: 4 }}>
                  Approve
                </button>
                <button onClick={() => handleApproval(run.id, false)} style={{ padding: "0.4rem 0.8rem", background: "#dc2626", color: "#fff", border: "none", borderRadius: 4 }}>
                  Reject
                </button>
              </div>
            )}
          </div>
        ))}
      </div>
    </main>
  );
}
