import { useCallback, useState } from "react";
import {
  LiveKitRoom,
  RoomAudioRenderer,
  BarVisualizer,
  useVoiceAssistant,
  useTranscriptions,
} from "@livekit/components-react";

// Where the token server lives. Override at build time with VITE_TOKEN_SERVER_URL.
const TOKEN_SERVER =
  import.meta.env.VITE_TOKEN_SERVER_URL || "http://localhost:8080";

export default function App() {
  const [conn, setConn] = useState(null); // { token, url }
  const [connecting, setConnecting] = useState(false);
  const [error, setError] = useState("");

  const start = useCallback(async () => {
    setConnecting(true);
    setError("");
    try {
      const res = await fetch(`${TOKEN_SERVER}/token`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
      });
      if (!res.ok) throw new Error(`token server: ${res.status}`);
      const data = await res.json();
      setConn({ token: data.token, url: data.url });
    } catch (e) {
      setError(e.message || "Could not start the call.");
    } finally {
      setConnecting(false);
    }
  }, []);

  return (
    <div className="app">
      <header>
        <h1>Annapurna</h1>
        <p>Restaurant reservations, by voice.</p>
      </header>

      {!conn ? (
        <div className="lobby">
          <button className="primary" onClick={start} disabled={connecting}>
            {connecting ? "Connecting…" : "Start call"}
          </button>
          <p className="hint">
            You'll be asked to allow your microphone. Say hello to begin.
          </p>
          {error && <p className="error">{error}</p>}
        </div>
      ) : (
        <LiveKitRoom
          serverUrl={conn.url}
          token={conn.token}
          connect
          audio
          video={false}
          onDisconnected={() => setConn(null)}
          className="room"
        >
          <RoomAudioRenderer />
          <VoicePanel onEnd={() => setConn(null)} />
        </LiveKitRoom>
      )}
    </div>
  );
}

function VoicePanel({ onEnd }) {
  const { state, audioTrack, agent } = useVoiceAssistant();
  const transcriptions = useTranscriptions(); // combined user + agent text
  const agentIdentity = agent?.identity;

  return (
    <div className="panel">
      <div className="viz">
        <BarVisualizer state={state} barCount={7} trackRef={audioTrack} />
        <div className="state">{labelFor(state)}</div>
      </div>

      <div className="transcript">
        {transcriptions.length === 0 ? (
          <p className="muted">Transcript will appear here…</p>
        ) : (
          transcriptions.map((t, i) => {
            const isAgent =
              agentIdentity && t.participantInfo?.identity === agentIdentity;
            return (
              <p key={i} className={`line ${isAgent ? "assistant" : "user"}`}>
                <span className="who">{isAgent ? "Annapurna" : "You"}:</span>{" "}
                {t.text}
              </p>
            );
          })
        )}
      </div>

      <button className="secondary" onClick={onEnd}>
        End call
      </button>
    </div>
  );
}

function labelFor(state) {
  switch (state) {
    case "listening":
      return "Listening…";
    case "thinking":
      return "Thinking…";
    case "speaking":
      return "Speaking…";
    default:
      return "Connecting…";
  }
}
