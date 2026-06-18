"use client";

import { useEffect, useState } from "react";
import { api, type StatusData } from "@/lib/api";

export default function DashboardPage() {
  const [status, setStatus] = useState<StatusData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api.status().then(setStatus).catch((e) => setError(e.message)).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-zinc-500">Loading status...</div>;
  if (error) return <div className="text-red-500">Error: {error}</div>;
  if (!status) return null;

  const metrics: [string, number, string][] = [
    ["Documents", status.documents, "Canonical markdown sources"],
    ["Chunks", status.chunks, "Semantic document fragments"],
    ["Vector Entries", status.vector_entries, "Embedded chunks in ChromaDB"],
    ["Entities", status.entities, "Named entities extracted"],
    ["Concepts", status.concepts, "Key concepts identified"],
    ["Claims", status.claims, "Factual claims extracted"],
    ["Graph Nodes", status.graph_nodes, "Knowledge graph vertices"],
    ["Graph Edges", status.graph_edges, "Knowledge graph relationships"],
  ];

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Knowledge Base Dashboard</h1>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {metrics.map(([label, value, desc]) => (
          <div key={label} className="border border-zinc-200 dark:border-zinc-800 rounded-xl p-4 bg-white dark:bg-zinc-900">
            <div className="text-3xl font-bold text-zinc-900 dark:text-zinc-100">{value}</div>
            <div className="text-sm font-medium text-zinc-600 dark:text-zinc-400 mt-1">{label}</div>
            <div className="text-xs text-zinc-400 dark:text-zinc-500 mt-1">{desc}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
