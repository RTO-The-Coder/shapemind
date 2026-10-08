import { TopBar } from "./components/TopBar";
import styles from './App.module.css';
import { useState } from "react";
import { ChatPanel } from "./components/ChatPanel";
import { scenario1Turn } from "./samples/scenario1";
import { Stage } from "./components/Stage";

export default function App() {
  const [example, setExample] = useState(0);

  return (
    <>
      <TopBar activeExample={example} onSelectExample={setExample} />
      <main className={styles.main}>
        <ChatPanel turn={scenario1Turn} />
        <Stage turn={scenario1Turn} />
      </main>
    </>
  );
}