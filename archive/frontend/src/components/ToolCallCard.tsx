import type { ToolCall } from "../chat/types";
import { LibraryTag } from "./LibraryTag";
import styles from './ToolCallCard.module.css';

export function ToolCallCard({ call }: { call: ToolCall }) {
    return (
        <div className={styles.step}>
            <div className={styles.num}>{call.n}</div>
            <div className={styles.call}>
                <LibraryTag library={call.library} />
                <span className={styles.display}>{call.display}</span>
                <div className={styles.result}>→ {call.result}</div>
            </div>
        </div>
    );
}