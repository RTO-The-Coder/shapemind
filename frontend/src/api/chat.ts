import type { Turn } from "../chat/types";
import type { Language } from "../i18n";

const API_URL = "http://localhost:8000/api/chat";

export type ToolResult = {
  ok: boolean;
  summary: string;
  values: Record<string, number>;
  exact: Record<string, string>;
  ids: string[];
  warnings: string[];
  error: string | null;
};

export type Step = {
  n: number;
  tool: string;
  arguments: string; // JSON text exactly as the LLM sent it
  result: ToolResult;
};

export type AgentRun = {
  question: string;
  model: string;
  steps: Step[];
  answer: string;
  status: "answered" | "stopped" | "error";
  duration_ms: number;
};

export type ChatResponse = {
  conversation_id: string;
  run: AgentRun;
  turn: Turn; // what the UI draws: tool cards, answer, cards, scene
};

/** POST the question to the backend; returns the AgentRun JSON as it came. */
export async function postChat(
  question: string,
  conversationId: string | null,
  language: Language,
): Promise<ChatResponse> {
  const response = await fetch(API_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      conversation_id: conversationId,
      language,
    }),
  });
  return response.json();
}
