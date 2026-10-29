import { useState } from "react";
import { postChat } from "./api/chat";
import { ChatPanel } from "./components/ChatPanel";

export default function App() {
    const [json, setJson] = useState("");
    const [sending, setSending] = useState(false);

    async function send(question: string) {
        setSending(true);
        setJson("Thinking…");
        try {
            const data = await postChat(question);
            setJson(JSON.stringify(data, null, 2)); // pretty-printed, otherwise as it came
        } catch (error) {
            setJson(`Could not reach the API: ${error}`);
        } finally {
            setSending(false);
        }
    }

    return <ChatPanel json={json} sending={sending} onSend={send} />;
}
