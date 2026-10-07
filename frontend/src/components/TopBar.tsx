import styles from './TopBar.module.css';

export function TopBar() {
    return (
        <header className={styles.bar}>
            <div className={styles.logo}>
                Shape<span>Mind</span>
            </div>
            <div className={styles.sub}>AI agent · SymPy · NumPy · Shapely · JSXGraph</div>
        </header>
    );
}