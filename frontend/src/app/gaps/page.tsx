"use client";

import { useEffect, useState } from "react";
import { api, type GapData } from "@/lib/api";

export default function GapsPage() {
  const [data, setData] = useState<GapData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api.gaps().then(setData).catch((e) => setError(e.message)).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-zinc-500">Analyzing knowledge gaps...</div>;
  if (error) return <div className="text-red-500">Error: {error}</div>;

  return (
    <div>
      <h1 className="text-2xl font-bold mb-2">Knowledge Gaps</h1>
      <p className="text-sm text-zinc-500 dark:text-zinc-400 mb-6">
        The system identifies sparse regions in the knowledge graph and generates questions to help fill them.
      </p>
      {!data || data.questions.length === 0 ? (
        <div className="text-zinc-500">No knowledge gaps detected. The graph appears well-connected.</div>
      ) : (
        <div className="flex flex-col gap-3">
          {data.questions.map((q, i) => (
            <div key={i} className="border border-zinc-200 dark:border-zinc-800 rounded-xl p-4 bg-white dark:bg-zinc-900">
              <div className="flex items-start gap-3">
                <span className="text-xs font-bold text-zinc-400 bg-zinc-100 dark:bg-zinc-800 rounded-full w-6 h-6 flex items-center justify-center shrink-0">
                  {i + 1}
                </span>
                <div>
                  <div className="text-sm text-zinc-800 dark:text-zinc-200">{q.text}</div>
                  {q.region && (
                    <div className="text-xs text-zinc-400 dark:text-zinc-500 mt-1 font-mono">Region: {q.region}</div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
