import { useEffect, useRef, useState } from "react";
import { LogOut, Plus, Send, ShoppingBag, MapPin, Check, Mic, MicOff, Volume2, VolumeX } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import AuthScreen from "./AuthScreen";
import ProfileModal from "./ProfileModal";
import SidePanel from "./SidePanel";
import ExploreView from "./ExploreView";
import { API_BASE, getCart, getProfile, resetChat, streamChat } from "./api";
import "./App.css";

const SUGGESTIONS = [
  ["🌶️", "Spicy and quick", "Order something spicy under 300 that arrives in 30 minutes"],
  ["🍛", "Biryani night", "Show me top-rated biryani under 400"],
  ["🥗", "Healthy & light", "Suggest something healthy and light under 300"],
  ["⚡", "Fastest right now", "Pick the fastest dish under 250 from a top-rated open restaurant and preview my order"],
];

// What the user sees while Genie works (instead of tool names and JSON).
const TOOL_LABELS = {
  search_restaurants: "Searching restaurants",
  get_menu: "Reading the menu",
  add_to_cart: "Adding to your cart",
  update_cart_item: "Updating quantity",
  remove_from_cart: "Removing from cart",
  clear_cart: "Clearing your cart",
  view_cart: "Checking your cart",
  preview_order: "Preparing your order preview",
  place_order: "Placing your order",
  track_order: "Tracking your order",
  cancel_order: "Cancelling your order",
};

function PreviewCard({ data, canAnswer, onYes, onChange }) {
  return (
    <div className="preview">
      <div className="preview-head">🧾 {data.restaurant.name}</div>
      {data.items.map((item) => (
        <div className="row" key={item.dish_id}>
          <span>{item.quantity} × {item.name}</span><span>₹{item.line_total}</span>
        </div>
      ))}
      <div className="row total"><span>Total</span><span>₹{data.total}</span></div>
      {data.eta_minutes && <small>🛵 Arrives in about {data.eta_minutes} min</small>}
      <small>📍 {data.delivery_address}</small>
      {data.needs_extra_confirmation && <small>Above ₹2,000: Genie will ask you twice.</small>}
      {canAnswer && (
        <div className="preview-actions">
          <button className="primary" onClick={onYes}>Yes, place it</button>
          <button className="ghost" onClick={onChange}>Change something</button>
        </div>
      )}
    </div>
  );
}

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("token"));
  const [profile, setProfile] = useState(null);
  const [editing, setEditing] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [cart, setCart] = useState(null);
  const [tab, setTab] = useState("cart");
  const [view, setView] = useState("genie"); // "genie" or "explore"
  const [panelOpen, setPanelOpen] = useState(false);
  const bottomRef = useRef(null);
  const inputRef = useRef(null);
  const [listening, setListening] = useState(false);
  const [voiceOn, setVoiceOn] = useState(false);
  const recognitionRef = useRef(null);
  const audioRef = useRef(null);

  const speak = async (text) => {
    if (!voiceOn || !text) return;
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current = null;
    }
    const clean = text.replace(/[*_`#|>-]/g, "").replace(/\s+/g, " ").trim().slice(0, 400);
    if (!clean) return;

    try {
      const res = await fetch(`${API_BASE}/api/tts`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ text: clean }),
      });
      if (!res.ok) throw new Error("tts failed");
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audioRef.current = audio;
      audio.onended = () => URL.revokeObjectURL(url);
      await audio.play();
    } catch {
      if ("speechSynthesis" in window) {
        const u = new SpeechSynthesisUtterance(clean);
        u.lang = "en-IN";
        window.speechSynthesis.speak(u);
      }
    }
  };

  const toggleMic = () => {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      addMessage({ sender: "genie", text: "Voice input works best in Chrome or Edge." });
      return;
    }
    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }
    const rec = new SpeechRec();
    rec.lang = "en-IN";
    rec.interimResults = true;
    rec.continuous = false;
    rec.onresult = (event) => {
      const transcript = Array.from(event.results).map((r) => r[0].transcript).join("");
      setInput(transcript);
      if (event.results[event.results.length - 1].isFinal && transcript.trim()) {
        setListening(false);
        sendMessage(transcript);
      }
    };
    rec.onerror = () => setListening(false);
    rec.onend = () => setListening(false);
    recognitionRef.current = rec;
    setListening(true);
    rec.start();
  };

  const logout = () => {
    localStorage.removeItem("token");
    setToken(null); setProfile(null); setMessages([]); setCart(null);
  };

  const handleLogin = (newToken) => {
    localStorage.setItem("token", newToken);
    setToken(newToken);
  };

  const refreshCart = () => getCart(token).then(setCart).catch(() => {});

  useEffect(() => {
    if (!token) return;
    getProfile(token)
      .then((p) => { setProfile(p); if (!p.city || !p.address) setEditing(true); })
      .catch((e) => { if (e.status === 401) logout(); });
    refreshCart();
  }, [token]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, busy]);

  if (!token) return <AuthScreen onLogin={handleLogin} />;

  const addMessage = (message) =>
    setMessages((previous) => [...previous, { id: crypto.randomUUID(), ...message }]);

  const handleEvent = (event) => {
    if (event.type === "tool_call") {
      addMessage({ sender: "tool", text: TOOL_LABELS[event.name] || "Working" });
    } else if (event.type === "tool_result") {
      if (!event.ok) {
        const clean = (event.text || "That step didn't go through")
          .replace(/^[a-z_]+:\s*/i, "");
        addMessage({ sender: "tool", text: clean, failed: true });
      }
      refreshCart();
    } else if (event.type === "preview") {
      addMessage({ sender: "preview", data: event.data });
    } else if (event.type === "assistant" || event.type === "error") {
      addMessage({ sender: "genie", text: event.text });
      speak(event.text);
    }
  };

  const sendMessage = async (message = input) => {
    const trimmed = message.trim();
    if (!trimmed || busy) return;
    addMessage({ sender: "user", text: trimmed });
    setInput("");
    setBusy(true);
    try {
      await streamChat(token, trimmed, handleEvent);
    } catch (err) {
      addMessage({ sender: "genie", text: err.message });
    } finally {
      setBusy(false);
      refreshCart();
    }
  };

  const newChat = async () => {
    if (busy) return;
    await resetChat(token);
    setMessages([]);
  };

  const profileSaved = async (updated) => {
    setProfile(updated);
    setEditing(false);
    await newChat();
  };

  const displayName = profile?.username?.startsWith("eval_") ? "there" : (profile?.username || "there");
  const addressLabel = !profile?.city
    ? "Set your address"
    : profile.address?.toLowerCase().includes(profile.city.toLowerCase())
      ? profile.address
      : `${profile.address}, ${profile.city}`;

  const lastUserAt = messages.findLastIndex((m) => m.sender === "user");
  const lastPreviewAt = messages.findLastIndex((m) => m.sender === "preview");
  const count = cart?.items.reduce((sum, item) => sum + item.quantity, 0) || 0;

  return (
    <div className="shell">
      <header className="top">
        <div className="logo"><span className="logo-mark">T</span> twiggy<b>genie</b></div>
        <button className="pill address" onClick={() => setEditing(true)}>
          <MapPin size={15} />
          <span>{addressLabel}</span>
        </button>
        <div className="mode-switch">
          <button className={view === "genie" ? "on" : ""} onClick={() => setView("genie")}>
            Genie
          </button>
          <button className={view === "explore" ? "on" : ""} onClick={() => setView("explore")}>
            Explore
          </button>
        </div>
        <div className="top-right">
          <button className="pill" onClick={newChat} disabled={busy}><Plus size={15} /> <span>New chat</span></button>
          <button className="pill cart-toggle" onClick={() => setPanelOpen(true)}>
            <ShoppingBag size={15} /> {count}
          </button>
          <button className="avatar" onClick={() => setEditing(true)} title="Edit profile">
            {profile?.username?.startsWith("eval_") ? "G" : profile?.username?.[0]?.toUpperCase()}
          </button>
          <button className="icon" onClick={logout} aria-label="Log out"><LogOut size={18} /></button>
        </div>
      </header>

      <div className="body">
        {view === "explore" ? (
          <ExploreView token={token} profile={profile} onCartUpdate={setCart} />
        ) : (
          <main className="chat">
            <div className="scroll">
              {messages.length === 0 ? (
                <div className="welcome">
                  <div className="genie-orb">T</div>
                  <h1>Hi {displayName}, <em>what are you craving?</em></h1>
                  <p>Ask in your own words. I check your diet and allergies before anything reaches your cart.</p>
                  <div className="suggestions">
                    {SUGGESTIONS.map(([emoji, title, prompt]) => (
                      <button key={title} onClick={() => sendMessage(prompt)}>
                        <span>{emoji}</span><strong>{title}</strong><small>{prompt}</small>
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="messages">
                  {messages.map((m, i) => {
                    if (m.sender === "tool") {
                      return (
                        <div className={`trace ${m.failed ? "failed" : ""}`} key={m.id}>
                          {!m.failed && <Check size={12} />} {m.text}
                        </div>
                      );
                    }
                    if (m.sender === "preview") {
                      return (
                        <PreviewCard key={m.id} data={m.data}
                          canAnswer={!busy && i === lastPreviewAt && i > lastUserAt}
                          onYes={() => sendMessage("yes")}
                          onChange={() => inputRef.current.focus()} />
                      );
                    }
                    return (
                      <div className={`bubble-row ${m.sender}`} key={m.id}>
                        {m.sender === "genie" && <div className="mini">🧞</div>}
                        <div className="bubble">
                          {m.sender === "genie"
                            ? <ReactMarkdown remarkPlugins={[remarkGfm]}>{m.text}</ReactMarkdown>
                            : m.text}
                        </div>
                      </div>
                    );
                  })}
                  {busy && <div className="typing"><i /><i /><i /></div>}
                  <div ref={bottomRef} />
                </div>
              )}
            </div>

            <form className="composer" onSubmit={(e) => { e.preventDefault(); sendMessage(); }}>
              <button
                type="button"
                className={`composer-icon ${listening ? "listening" : ""}`}
                onClick={toggleMic}
                title={listening ? "Stop listening" : "Speak in English or Hinglish"}
                aria-label="Voice input"
              >
                {listening ? <MicOff size={18} /> : <Mic size={18} />}
              </button>
              <input
                ref={inputRef}
                value={input}
                aria-label="Message Genie"
                placeholder={listening ? "Listening..." : "Ask in English or Hinglish — e.g. kuch teekha under ₹300"}
                onChange={(e) => setInput(e.target.value)}
              />
              <button
                type="button"
                className={`composer-icon ${voiceOn ? "voice-on" : ""}`}
                onClick={() => {
                  if (voiceOn) {
                    audioRef.current?.pause();
                    window.speechSynthesis?.cancel();
                  }
                  setVoiceOn((v) => !v);
                }}
                title={voiceOn ? "Mute Genie voice" : "Read replies aloud"}
                aria-label="Toggle voice replies"
              >
                {voiceOn ? <Volume2 size={18} /> : <VolumeX size={18} />}
              </button>
              <button type="submit" disabled={!input.trim() || busy} aria-label="Send message">
                <Send size={18} />
              </button>
            </form>
          </main>
        )}

        <SidePanel tab={tab} setTab={setTab} open={panelOpen} onClose={() => setPanelOpen(false)}
          token={token} cart={cart} budget={profile?.budget || 500} busy={busy} onChange={setCart}
          onCheckout={() => {
            setPanelOpen(false);
            setView("genie");
            sendMessage("Preview my order");
          }} />
      </div>

      {editing && profile && (
        <ProfileModal token={token} profile={profile} onSaved={profileSaved}
          onClose={() => setEditing(false)} />
      )}
    </div>
  );
}
