
import { useState } from "react";
import {
  Sparkles,
  Utensils,
  Plus,
  MessageCircle,
  Send,
  ShoppingBag,
  MapPin,
  Clock3,
  Leaf,
  ChefHat,
  Menu,
  X,
} from "lucide-react";
import "./App.css";

const suggestions = [
  {
    icon: <Leaf size={18} />,
    title: "Healthy & light",
    prompt: "Suggest something healthy and light.",
  },
  {
    icon: <Utensils size={18} />,
    title: "Indian favourites",
    prompt: "Show me some popular Indian dishes.",
  },
  {
    icon: <ChefHat size={18} />,
    title: "Something special",
    prompt: "Surprise me with something delicious.",
  },
];

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const sendMessage = (message = input) => {
    const trimmed = message.trim();
    if (!trimmed) return;

    setMessages((previous) => [
      ...previous,
      { id: Date.now(), text: trimmed, sender: "user" },
      {
        id: Date.now() + 1,
        text: "Your message has been received! I'll be connected to the Twiggy Genie ordering assistant in the next development stage.",
        sender: "genie",
      },
    ]);
    setInput("");
  };

  const startNewChat = () => {
    setMessages([]);
    setInput("");
  };

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? "open" : "closed"}`}>
        <div className="brand">
          <div className="brand-icon">
            <Utensils size={23} />
          </div>
          {sidebarOpen && (
            <div className="brand-name">
              <h2>twiggy<span>genie</span></h2>
              <p>Your food companion</p>
            </div>
          )}
          <button
            className="icon-button sidebar-toggle"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close sidebar"
          >
            <X size={19} />
          </button>
        </div>

        <button className="new-chat-button" onClick={startNewChat}>
          <Plus size={19} />
          {sidebarOpen && "New chat"}
        </button>

        {sidebarOpen && (
          <>
            <div className="sidebar-section">
              <p className="sidebar-label">YOUR SPACE</p>
              <button className="nav-item active">
                <MessageCircle size={18} />
                <span>Food assistant</span>
              </button>
              <button className="nav-item">
                <ShoppingBag size={18} />
                <span>My orders</span>
              </button>
            </div>

            <div className="sidebar-bottom">
              <div className="location-card">
                <MapPin size={17} />
                <div>
                  <span>DELIVERING TO</span>
                  <strong>Set your address</strong>
                </div>
              </div>
              <div className="profile">
                <div className="profile-avatar">G</div>
                <div className="profile-info">
                  <strong>Guest user</strong>
                  <span>Welcome to Twiggy</span>
                </div>
              </div>
            </div>
          </>
        )}
      </aside>

      <main className="main-area">
        <header className="topbar">
          {!sidebarOpen && (
            <button
              className="icon-button"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open sidebar"
            >
              <Menu size={21} />
            </button>
          )}
          <div className="topbar-title">
            <span className="online-dot" />
            <span>Genie is ready</span>
          </div>
          <div className="topbar-right">
            <span className="delivery-status">
              <Clock3 size={15} /> Smart ordering
            </span>
            <button className="cart-button" aria-label="Shopping cart">
              <ShoppingBag size={19} />
              <span>Cart</span>
            </button>
          </div>
        </header>

        <section className="chat-area">
          <div className="chat-content">
            {messages.length === 0 ? (
              <div className="welcome-screen">
                <div className="welcome-icon">
                  <Sparkles size={27} />
                </div>
                <p className="eyebrow">YOUR PERSONAL FOOD ASSISTANT</p>
                <h1>
                  Hungry?
                  <br />
                  <span>Let's find your happy plate.</span>
                </h1>
                <p className="welcome-description">
                  Tell me what you're craving. I'll help you discover
                  restaurants, explore menus and make ordering easier.
                </p>

                <div className="suggestion-heading">
                  <span>NOT SURE WHAT TO EAT?</span>
                  <span className="suggestion-hint">Try asking me</span>
                </div>

                <div className="suggestion-grid">
                  {suggestions.map((suggestion) => (
                    <button
                      className="suggestion-card"
                      key={suggestion.title}
                      onClick={() => sendMessage(suggestion.prompt)}
                    >
                      <span className="suggestion-icon">
                        {suggestion.icon}
                      </span>
                      <span>{suggestion.title}</span>
                      <span className="suggestion-arrow">↗</span>
                    </button>
                  ))}
                </div>

                <div className="welcome-note">
                  <Sparkles size={15} />
                  Good food. Good mood. Great choices.
                </div>
              </div>
            ) : (
              <div className="message-list">
                <div className="conversation-heading">
                  <span className="conversation-icon">
                    <Sparkles size={17} />
                  </span>
                  <span>Your conversation</span>
                </div>

                {messages.map((message) => (
                  <div
                    className={`message-row ${message.sender}`}
                    key={message.id}
                  >
                    {message.sender === "genie" && (
                      <div className="message-avatar">
                        <Sparkles size={17} />
                      </div>
                    )}
                    <div className="message-bubble">{message.text}</div>
                    {message.sender === "user" && (
                      <div className="user-avatar">Y</div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="composer-area">
            <form
              className="composer"
              onSubmit={(event) => {
                event.preventDefault();
                sendMessage();
              }}
            >
              <input
                value={input}
                onChange={(event) => setInput(event.target.value)}
                placeholder="Tell Genie what you're craving..."
                aria-label="Message Genie"
              />
              <button
                className="send-button"
                type="submit"
                disabled={!input.trim()}
                aria-label="Send message"
              >
                <Send size={18} />
              </button>
            </form>
            <p className="composer-footnote">
              <Sparkles size={12} />
              Twiggy Genie can make mistakes. Check your order before confirming.
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
