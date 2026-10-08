import { Fragment } from "react";
import { useTranslation } from "react-i18next";
import { LANGUAGES } from "../i18n";
import styles from "./LanguageSwitcher.module.css";

export function LanguageSwitcher() {
    const { i18n } = useTranslation();
    const current = i18n.resolvedLanguage;

    return (
        <div className={styles.switcher}>
            {LANGUAGES.map((lng, i) => (
                <Fragment key={lng}>
                    {i > 0 && " · "}
                    <button
                        className={lng === current ? `${styles.lang} ${styles.on}` : styles.lang}
                        onClick={() => i18n.changeLanguage(lng)}>
                        {lng.toUpperCase()}
                    </button>
                </Fragment>
            ))}
        </div>
    );
}
