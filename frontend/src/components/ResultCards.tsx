import type { ResultCard } from "../chat/types";
import styles from './ResultCards.module.css';

export function ResultCards({ cards }: { cards: ResultCard[] }) {
    return (
        <div className={styles.cards}>
            {cards.map((card, i) => (
                <div key={`${i}-${card.label}`} className={styles.card}>
                    <div className={styles.label}>{card.label}</div>
                    <div className={styles.value}>{card.value}</div>
                    <div className={styles.note}>{card.note}</div>
                </div>
            ))}
        </div>
    )
}