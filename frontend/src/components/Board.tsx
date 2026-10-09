import { useEffect, useRef } from "react";
import JXG, { JSXGraph } from "jsxgraph";
import { rendererScene } from "../scene/renderScene";
import type { Scene } from "../scene/types";
import styles from './Board.module.css';

export function Board({ scene }: { scene: Scene }) {
    const boxRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        if (!boxRef.current)
            return;
        const axis = scene.viewport?.axis ?? false;
        const board = JXG.JSXGraph.initBoard(boxRef.current, {
            boundingbox: scene.viewport?.bbox ?? [-5, 5, 5, -5],
            axis,
            keepaspectratio: !axis,
            showNavigation: false,
            showCopyright: false,
        });
        rendererScene(board, scene);
        return () => JSXGraph.freeBoard(board);
    }, [scene]);

    return <div ref={boxRef} className={styles.board} />;
}