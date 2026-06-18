const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetchJSON<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API error ${res.status}: ${text.slice(0, 200)}`);
  }
  return res.json();
}

export interface StatusData {
  documents: number;
  chunks: number;
  entities: number;
  concepts: number;
  claims: number;
  insights: number;
  vector_entries: number;
  graph_nodes: number;
  graph_edges: number;
}

export interface GraphData {
  nodes: { id: string; type: string; label: string }[];
  edges: { source: string; target: string; type: string }[];
}

export interface SearchResult {
  id: string;
  content: string;
  distance: number;
  metadata: Record<string, string>;
}

export interface SearchData {
  vector_results: SearchResult[];
  graph_chunks: string[];
  graph_entities: { id: string; type: string; label: string }[];
}

export interface AskData {
  response: string;
  query: string;
}

export interface GapData {
  questions: { text: string; region: string }[];
}

export interface IngestData {
  documents: number;
  chunks: number;
  embedded: number;
  graph_nodes: number;
  graph_edges: number;
}

export const api = {
  status: () => fetchJSON<StatusData>("/api/status"),
  graph: (limit = 500) => fetchJSON<GraphData>(`/api/graph?limit=${limit}`),
  search: (query: string, topK = 10) =>
    fetchJSON<SearchData>(`/api/search?query=${encodeURIComponent(query)}&top_k=${topK}`),
  ask: (query: string, useReasoning = false) =>
    fetchJSON<AskData>("/api/ask", {
      method: "POST",
      body: JSON.stringify({ query, use_reasoning: useReasoning }),
    }),
  gaps: () => fetchJSON<GapData>("/api/gaps"),
  ingest: (opts: { dir?: string; rebuild?: boolean; extract?: boolean } = {}) =>
    fetchJSON<IngestData>("/api/ingest", {
      method: "POST",
      body: JSON.stringify(opts),
    }),
};
