import { useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import Markdown from "react-markdown";
import type { Turn } from "../chat/types";
import { ToolCallCard } from "./ToolCallCard";
import styles from "./ChatPanel.module.css";

type Props = {
    turns: Turn[]; // the conversation so far, oldest first
    selected: number; // the turn the stage shows
    sending: boolean;
    error: string;
    onSend: (question: string) => void;
    onSelect: (index: number) => void;
};

type FormProps = {
    disabled: boolean;
    onSubmit: (question: string) => void;
};

function QuestionForm({ disabled, onSubmit }: FormProps) {
    const { t: tran } = useTranslation();
    const [text, setText] = useState("");

    return (
        <form
            className={styles.input}
            onSubmit={(e) => {
                e.preventDefault();
                const question = text.trim();
                if (!question || disabled) return;
                setText(""); // empty box, ready for the follow-up
                onSubmit(question);
            }}
        >
            <textarea
                rows={3}
                value={text}
                placeholder={tran("chat.placeholder")}
                onChange={(e) => setText(e.target.value)}
                onKeyDown={(e) => {
                    if (e.key === "Enter" && !e.shiftKey) {
                        e.preventDefault(); // Enter sends, Shift+Enter is a new line
                        e.currentTarget.form?.requestSubmit();
                    }
                }}
            />
            <button type="submit" disabled={disabled}>
                {tran("chat.send")}
            </button>
        </form>
    );
}

type ExchangeProps = {
    turn: Turn;
    latest: boolean;
    selected: boolean;
    onSelect: () => void;
};

function Exchange({ turn, latest, selected, onSelect }: ExchangeProps) {
    const { t: tran } = useTranslation();
    // the newest plan is open, older ones are one line; a click flips either
    const [flipped, setFlipped] = useState(false);
    const open = latest !== flipped;

    return (
        <article className={styles.exchange}>
            <p
                className={selected ? `${styles.question} ${styles.selected}` : styles.question}
                onClick={onSelect}
            >
                {turn.prompt}
            </p>
            {open ? (
                <div className={styles.planBlock}>
                    <div className={styles.plan}>{tran("chat.plan")}</div>
                    {turn.toolCalls.map((call) => (
                        <ToolCallCard key={call.n} call={call} />
                    ))}
                </div>
            ) : (
                <button className={styles.collapsed} onClick={() => setFlipped(true)}>
                    {tran("chat.toolCalls", { count: turn.toolCalls.length })}
                </button>
            )}
            <div className={styles.answer}>
                <Markdown>{turn.answer}</Markdown>
            </div>
        </article>
    );
}

export function ChatPanel({ turns, selected, sending, error, onSend, onSelect }: Props) {
    const { t: tran } = useTranslation();
    const [asked, setAsked] = useState(""); // shown while we wait for the answer
    const end = useRef<HTMLDivElement>(null);

    useEffect(() => {
        end.current?.scrollIntoView({ behavior: "smooth" }); // keep the newest exchange in view
    }, [turns, sending]);

    function submit(question: string) {
        setAsked(question);
        onSend(question);
    }

    return (
        <section className={styles.panel}>
            <div className={styles.log}>
                {turns.map((turn, i) => (
                    <Exchange
                        key={i}
                        turn={turn}
                        latest={i === turns.length - 1}
                        selected={i === selected}
                        onSelect={() => onSelect(i)}
                    />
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
            <QuestionForm disabled={sending} onSubmit={submit} />
        </section>
    );
}
