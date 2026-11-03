import { useTranslation } from "react-i18next";
import styles from './ExampleChips.module.css';

const EXAMPLES = ["triangle", "trig", "word", "overlap", "ambiguous"] as const;

type Props = {
    active: number;
    onSelect: (index: number) => void;
}

export function ExampleChips({ active, onSelect }: Props) {
    const { t: tran } = useTranslation();
    return (
        <nav className={styles.chips}>
            {EXAMPLES.map((key, i) => (
                <button
                    key={key}
                    className={i === active ? `${styles.chip} ${styles.on}` : styles.chip}
                    onClick={() => onSelect(i)}>
                    {i + 1} · {tran(`topbar.examples.${key}`)}
                </button>
            ))}
        </nav>
    )
}