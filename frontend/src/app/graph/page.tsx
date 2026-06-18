"use client";

import { useEffect, useState, useCallback, useRef } from "react";
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  type Node,
  type Edge,
  type NodeTypes,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { api, type GraphData } from "@/lib/api";

const TYPE_COLORS: Record<string, string> = {
  document: "#6366f1",
  chunk: "#8b5cf6",
  entity: "#10b981",
  concept: "#f59e0b",
  claim: "#ef4444",
  insight: "#3b82f6",
  Specification: "#06b6d4",
  Module: "#ec4899",
  Document: "#6366f1",
};

function GraphNode({ data }: { data: { label: string; type: string } }) {
  const color = TYPE_COLORS[data.type] || "#71717a";
  return (
    <div
      className="px-3 py-1.5 rounded-full text-xs font-medium shadow-sm border-2 text-white"
      style={{ backgroundColor: color, borderColor: color }}
    >
      {data.label.slice(0, 30)}
    </div>
  );
}

const nodeTypes: NodeTypes = { default: GraphNode };

export default function GraphPage() {
  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api
      .graph(1000)
      .then((data: GraphData) => {
        const positions = data.nodes.map((_, i) => {
          const angle = (2 * Math.PI * i) / data.nodes.length;
          const radius = Math.min(400, data.nodes.length * 30);
          return { x: radius * Math.cos(angle), y: radius * Math.sin(angle) };
        });
        const ns: Node[] = data.nodes.map((n, i) => ({
          id: n.id,
          type: "default",
          position: positions[i] || { x: 0, y: 0 },
          data: { label: n.label || n.id, type: n.type },
        }));
        const es: Edge[] = data.edges.map((e, i) => ({
          id: `e-${i}`,
          source: e.source,
          target: e.target,
          type: "smoothstep",
          animated: true,
          style: { stroke: "#71717a", strokeWidth: 1, opacity: 0.5 },
          label: e.type,
        }));
        setNodes(ns);
        setEdges(es);
      })
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [setNodes, setEdges]);

  if (loading) return <div className="text-zinc-500">Loading graph...</div>;
  if (error) return <div className="text-red-500">Error: {error}</div>;

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Knowledge Graph</h1>
      <div className="text-xs text-zinc-500 mb-3">
        {nodes.length} nodes · {edges.length} edges
      </div>
      <div ref={containerRef} className="h-[600px] border border-zinc-200 dark:border-zinc-800 rounded-xl overflow-hidden">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          nodeTypes={nodeTypes}
          fitView
          attributionPosition="bottom-left"
        >
          <Background />
          <Controls />
          <MiniMap
            nodeColor={(n) => TYPE_COLORS[(n.data as { type: string }).type] || "#71717a"}
            className="rounded-lg border border-zinc-200 dark:border-zinc-800"
          />
        </ReactFlow>
      </div>
    </div>
  );
}
