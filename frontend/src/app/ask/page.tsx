"use client";

import { useState } from "react";
import { api } from "@/lib/api";

export default function AskPage() {
  const [query, setQuery] = useState("");
  const [response, setResponse] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [useReasoning, setUseReasoning] = useState(false);

  async function handleAsk(e: React.FormEvent) {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setError("");
    setResponse("");
    try {
      const data = await api.ask(query, useReasoning);
      setResponse(data.response);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Ask the Knowledge Base</h1>
      <form onSubmit={handleAsk} className="flex flex-col gap-3 mb-6">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask a question..."
          className="w-full px-4 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-sm"
        />
        <div className="flex items-center gap-4">
          <button
            type="submit"
            disabled={loading}
            className="px-5 py-2 rounded-lg bg-zinc-900 dark:bg-zinc-100 text-white dark:text-black text-sm font-medium hover:opacity-90 disabled:opacity-50"
          >
            {loading ? "Thinking..." : "Ask"}
          </button>
          <label className="flex items-center gap-2 text-sm text-zinc-600 dark:text-zinc-400 cursor-pointer">
            <input
              type="checkbox"
              checked={useReasoning}
              onChange={(e) => setUseReasoning(e.target.checked)}
              className="rounded"
            />
            Use reasoning synthesis
          </label>
        </div>
      </form>
      {error && <div className="text-red-500 mb-4 text-sm">{error}</div>}
      {response && (
        <div className="border border-zinc-200 dark:border-zinc-800 rounded-xl p-5 bg-white dark:bg-zinc-900">
          <div className="text-sm whitespace-pre-wrap leading-relaxed text-zinc-700 dark:text-zinc-300">{response}</div>
        </div>
      )}
    </div>
  );
}
