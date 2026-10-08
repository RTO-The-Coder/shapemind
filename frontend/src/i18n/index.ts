import i18n from "i18next";
import LanguageDetector from 'i18next-browser-languagedetector';
import { initReactI18next } from "react-i18next";

import enUi from "./locales/en/ui.json";
import deUi from "./locales/de/ui.json";
import frUi from "./locales/fr/ui.json";

export const LANGUAGES = ["en", "de", "fr"] as const;
export type Language = (typeof LANGUAGES)[number];

i18n
    .use(LanguageDetector)
    .use(initReactI18next)
    .init({
        resources: {
            en: { ui: enUi },
            de: { ui: deUi },
            fr: { ui: frUi },
        },
        defaultNS: "ui",
        supportedLngs: LANGUAGES,
        fallbackLng: "en",
        interpolation: { escapeValue: false }, // React already escapes text
        detection: {
            order: ["querystring", "localStorage", "navigator"],
            lookupQuerystring: "lang",
            lookupLocalStorage: "shapemind.lang",
            caches: ["localStorage"],
            convertDetectedLanguage: (lng) => lng.split("-")[0], // "de-CH" → "de"
        },
    });

i18n.on("languageChanged", (lng) => {
    document.documentElement.lang = lng;
});

export default i18n;