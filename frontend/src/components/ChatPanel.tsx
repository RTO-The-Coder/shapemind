import { useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import type { AgentRun, Step } from "../api/chat";
import styles from "./ChatPanel.module.css";

type Props = {
  runs: AgentRun[]; // the conversation so far, oldest first
  sending: boolean;
  error: string;
  onSend: (question: string) => void;
};

function callText(step: Step): string {
  try {
    const args = Object.entries(JSON.parse(step.arguments));
    return `${step.tool}(${args.map(([name, value]) => `${name}=${value}`).join(", ")})`;
  } catch {
    return `${step.tool}(${step.arguments})`; // broken JSON from the LLM: show it as it came
  }
}

/** Which library each tool uses: the badge on its card. */
const LIBRARY: Record<string, string> = {
  triangle_from_sas: "SymPy",
  triangle_from_sss: "SymPy",
  triangle_from_ssa: "SymPy",
  circumcircle: "SymPy",
};

/** Qwen's answer: one paragraph per line, **bold** shown as bold. */
function AnswerText({ text }: { text: string }) {
  return text
    .split("\n")
    .filter((line) => line.trim())
    .map((line, i) => (
      <p key={i}>
        {line
          .replace(/^- /, "• ")
          .split(/\*\*(.+?)\*\*/)
          .map((part, j) => (j % 2 ? <strong key={j}>{part}</strong> : part))}
      </p>
    ));
}

export function ChatPanel({ runs, sending, error, onSend }: Props) {
  const { t: tran } = useTranslation();
  const [question, setQuestion] = useState("");
  const [asked, setAsked] = useState(""); // shown while we wait for the answer
  const end = useRef<HTMLDivElement>(null);

  useEffect(() => {
    end.current?.scrollIntoView({ behavior: "smooth" }); // keep the newest exchange in view
  }, [runs, sending]);

  return (
    <section className={styles.panel}>
      <div className={styles.log}>
        {runs.map((run, i) => (
          <article key={i} className={styles.exchange}>
            <p className={styles.question}>{run.question}</p>
            {run.steps.length > 0 && (
              <h3 className={styles.plan}>{tran("chat.plan")}</h3>
            )}
            <ol className={styles.steps}>
              {run.steps.map((step) => (
                <li key={step.n} className={styles.step}>
                  <div className={styles.call}>
                    <span className={styles.badge}>
                      {LIBRARY[step.tool] ?? "?"}
                    </span>
                    <code>{callText(step)}</code>
                  </div>
                  <code className={styles.result}>
                    → {step.result.ok ? step.result.summary : step.result.error}
                  </code>
                </li>
              ))}
            </ol>
            <div className={styles.answer}>
              <AnswerText text={run.answer} />
            </div>
          </article>
        ))}
        {sending && (
          <article className={styles.exchange}>
            <p className={styles.question}>{asked}</p>
            <p className={styles.thinking}>{tran("chat.thinking")}</p>
          </article>
        )}
        {error && <p className={styles.error}>{error}</p>}
        <div ref={end} />
      </div>

      <form
        className={styles.input}
        onSubmit={(e) => {
          e.preventDefault();
          const text = question.trim();
          if (!text || sending) return;
          setAsked(text);
          setQuestion(""); // empty box, ready for the follow-up
          onSend(text);
        }}
      >
        <input
          value={question}
          placeholder={tran("chat.placeholder")}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button type="submit" disabled={sending}>
          {tran("chat.send")}
        </button>
      </form>
    </section>
  );
}
