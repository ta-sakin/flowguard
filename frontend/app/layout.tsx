import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "FlowGuard — Durable AI Workflow Engine",
  description: "Multi-tenant MCP & Agentic Workflow Orchestration",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={{ fontFamily: "system-ui, sans-serif", margin: 0, background: "#0b0f19", color: "#f3f4f6" }}>
        {children}
      </body>
    </html>
  );
}
