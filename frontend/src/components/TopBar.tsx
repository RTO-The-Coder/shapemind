import { useTranslation } from 'react-i18next';
import { ExampleChips } from './ExampleChips';
import { LanguageSwitcher } from './LanguageSwitcher';
import styles from './TopBar.module.css';

type Props = {
    activeExample: number;
    onSelectExample: (index: number) => void;
}

export function TopBar({ activeExample, onSelectExample }: Props) {
    const { t: tran } = useTranslation();
    return (
        <header className={styles.bar}>
            <div className={styles.logo}>
                Shape<span>Mind</span>
            </div>
            <div className={styles.sub}>{tran("topbar.subtitle")}</div>
            <ExampleChips active={activeExample} onSelect={onSelectExample} />
            <LanguageSwitcher />
        </header>
    );
}