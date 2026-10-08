import type { Turn } from "../chat/types";
import { LibraryTag } from "./LibraryTag";
import styles from './Stage.module.css';

export function Stage({ turn }: { turn: Turn }) {
    // every library used in this answer, once each, in order of first use
    const libraries = [...new Set(turn.toolCalls.map((call) => call.library))];

    return (
        <section className={styles.stages}>
            <div className={styles.head}>
                <h2 className={styles.title}>{turn.title}</h2>
                <span className={styles.subtitle}>· {turn.subtitle}</span>
                <div className={styles.legend}>
                    {libraries.map((library) => (
                        <LibraryTag key={library} library={library} />
                    ))}
                </div>
            </div>
            <div className={styles.board} />
        </section>
    )
}