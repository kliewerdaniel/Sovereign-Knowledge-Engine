"use client";

import { useState } from "react";
import { api, type SearchData } from "@/lib/api";

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setError("");
    try {
      const data = await api.search(query);
      setResults(data);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Search failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Search Knowledge Base</h1>
      <form onSubmit={handleSearch} className="flex gap-3 mb-6">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search query..."
          className="flex-1 px-4 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-sm"
        />
        <button
          type="submit"
          disabled={loading}
          className="px-5 py-2 rounded-lg bg-zinc-900 dark:bg-zinc-100 text-white dark:text-black text-sm font-medium hover:opacity-90 disabled:opacity-50"
        >
          {loading ? "Searching..." : "Search"}
        </button>
      </form>
      {error && <div className="text-red-500 mb-4 text-sm">{error}</div>}
      {results && (
        <div>
          {results.graph_entities.length > 0 && (
            <div className="mb-4 text-sm text-zinc-600 dark:text-zinc-400">
              Related entities: {results.graph_entities.map((e) => e.label).join(", ")}
            </div>
          )}
          <div className="flex flex-col gap-3">
            {results.vector_results.map((r) => (
              <div key={r.id} className="border border-zinc-200 dark:border-zinc-800 rounded-xl p-4 bg-white dark:bg-zinc-900">
                <div className="text-xs text-zinc-400 dark:text-zinc-500 mb-1 font-mono truncate">{r.id}</div>
                <div className="text-sm text-zinc-700 dark:text-zinc-300 mb-2">{r.content.slice(0, 300)}</div>
                <div className="text-xs text-zinc-400">distance: {r.distance.toFixed(4)}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
