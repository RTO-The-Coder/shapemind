const API_URL = "http://localhost:8000/api/chat";

/** POST the question to the backend; returns the AgentRun JSON as it came. */
export async function postChat(question: string): Promise<unknown> {
    const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
    });
    return response.json();
}
