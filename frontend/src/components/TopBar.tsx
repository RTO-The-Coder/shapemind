import { useTranslation } from 'react-i18next';
import { LanguageSwitcher } from './LanguageSwitcher';
import styles from './TopBar.module.css';

type Props = {
    onNewProblem: () => void;
    canReset: boolean;
}

export function TopBar({ onNewProblem, canReset }: Props) {
    const { t: tran } = useTranslation();
    return (
        <header className={styles.bar}>
            <div className={styles.logo}>
                Shape<span>Mind</span>
            </div>
            <div className={styles.sub}>{tran("topbar.subtitle")}</div>
            {canReset && (
                <button className={styles.reset} onClick={onNewProblem}>
                    + {tran("topbar.newProblem")}
                </button>
            )}
            <LanguageSwitcher />
        </header>
    );
}
