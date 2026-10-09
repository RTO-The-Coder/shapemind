import { useTranslation } from 'react-i18next';
import type { Turn } from '../chat/types';
import styles from './ChatPanel.module.css';
import { ToolCallCard } from './ToolCallCard';
import Markdown from 'react-markdown';

export function ChatPanel({ turn }: { turn: Turn }) {
    const { t: tran } = useTranslation();

    return (
        <section className={styles.panel}>
            <div className={styles.turns}>
                <div className={styles.user}>
                    {turn.prompt}
                </div>

                <div className={styles.plan}>
                    <div className={styles.label}>{tran("chat.plan")}</div>
                    {turn.toolCalls.map((call) => (
                        <ToolCallCard key={call.n} call={call} />
                    ))}
                </div>

                <div className={styles.answer}>
                    <Markdown>{turn.answer}</Markdown>
                </div>
            </div>

            <form className={styles.input} onSubmit={(e) => e.preventDefault()}>
                <textarea rows={1} placeholder={tran("chat.placeholder")} />
                <button type="submit">{tran("chat.send")}</button>
            </form>
        </section>
    );
}