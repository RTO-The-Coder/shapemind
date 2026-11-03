import type { Library } from "../chat/types";
import styles from './LibraryTag.module.css';

const NAMES: Record<Library, string> = {
    sympy: "SymPy",
    numpy: "NumPy",
    shapely: "Shapely",
    scene: "JSXGraph",
    llm: "LLM",
};

export function LibraryTag({ library }: { library: Library }) {
    return <span className={`${styles.tag} ${styles[library]}`}>{NAMES[library]}</span>;
}