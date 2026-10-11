import { TopBar } from "./components/TopBar";
import styles from './App.module.css';
import { useState } from "react";
import { ChatPanel } from "./components/ChatPanel";
import { scenario1Turn } from "./samples/scenario1";
import { scenario2Turn } from "./samples/scenario2";
import { scenario3Turn } from "./samples/scenario3";
import { scenario4Turn } from "./samples/scenario4";
import { scenario5Turn } from "./samples/scenario5";
import type { Turn } from "./chat/types";
import { Stage } from "./components/Stage";

// one sample per chip; 2–4 show screen 1 until their samples exist
const SAMPLES: Turn[] = [scenario1Turn, scenario2Turn, scenario3Turn, scenario4Turn, scenario5Turn];

export default function App() {
  const [example, setExample] = useState(0);
  const turn = SAMPLES[example];

  return (
    <>
      <TopBar activeExample={example} onSelectExample={setExample} />
      <main className={styles.main}>
        <ChatPanel turn={turn} />
        <Stage turn={turn} />
      </main>
    </>
  );
}