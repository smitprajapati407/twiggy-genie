import { useState } from "react";
import { Utensils } from "lucide-react";
import { login } from "./api";

export default function Login({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const submit = async (event) => {
    event.preventDefault();           // stop the browser from reloading the page
    setError("");
    try {
      onLogin(await login(username, password));
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="login-screen">
      <form className="login-card" onSubmit={submit}>
        <div className="brand-icon"><Utensils size={23} /></div>
        <h2>Sign in to Twiggy Genie</h2>
        <input placeholder="Username" value={username}
               onChange={(e) => setUsername(e.target.value)} />
        <input placeholder="Password" type="password" value={password}
               onChange={(e) => setPassword(e.target.value)} />
        {error && <p className="login-error">{error}</p>}
        <button type="submit" disabled={!username || !password}>Sign in</button>
      </form>
    </div>
  );
}