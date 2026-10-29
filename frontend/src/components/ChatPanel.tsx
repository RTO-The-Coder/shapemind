import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import styles from './ChatPanel.module.css';

type Props = {
    json: string;   // the AgentRun JSON, shown as it is
    sending: boolean;
    onSend: (question: string) => void;
}

export function ChatPanel({ json, sending, onSend }: Props) {
    const { t: tran } = useTranslation();
    const [question, setQuestion] = useState("");

    return (
        <section className={styles.panel}>
            <pre className={styles.json}>{json}</pre>

            <form className={styles.input} onSubmit={(e) => {
                e.preventDefault();
                if (question.trim()) onSend(question.trim());
            }}>
                <textarea rows={3} value={question} placeholder={tran("chat.placeholder")}
                    onChange={(e) => setQuestion(e.target.value)} />
                <button type="submit" disabled={sending}>{tran("chat.send")}</button>
            </form>
        </section>
    );
}