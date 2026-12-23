import { useState } from "react";
import ProfileFields, { EMPTY_PROFILE } from "./ProfileFields";
import { login, signup } from "./api";

export default function AuthScreen({ onLogin }) {
  const [mode, setMode] = useState("login");        // "login" or "register"
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [details, setDetails] = useState(EMPTY_PROFILE);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const registering = mode === "register";

  const submit = async (event) => {
    event.preventDefault();                          // no page reload
    setError("");
    if (registering && !details.city) return setError("Please pick your delivery city.");
    setBusy(true);
    try {
      const data = registering
        ? await signup({ username, password, ...details })
        : await login(username, password);
      onLogin(data.token);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth">
      <section className="auth-hero">
        <div className="logo"><span className="logo-mark">🧞</span> twiggy<b>genie</b></div>
        <h1>Just say<br />what you crave.</h1>
        <p>Genie finds it, checks it against your diet and allergies,
           and never orders without your yes.</p>
        <div className="floating" aria-hidden="true">
          <span>🍛</span><span>🥘</span><span>🍜</span><span>🍕</span><span>🥗</span><span>🍨</span>
        </div>
      </section>

      <section className="auth-side">
        <form className="auth-card" onSubmit={submit}>
          <div className="tabs">
            <button type="button" className={registering ? "" : "on"}
                    onClick={() => { setMode("login"); setError(""); }}>Sign in</button>
            <button type="button" className={registering ? "on" : ""}
                    onClick={() => { setMode("register"); setError(""); }}>Create account</button>
          </div>

          <label className="field">
            <span className="field-label">Username</span>
            <input required value={username} autoComplete="username"
                   onChange={(e) => setUsername(e.target.value)} />
          </label>
          <label className="field">
            <span className="field-label">Password{registering && " (8 or more characters)"}</span>
            <input required type="password" value={password}
                   autoComplete={registering ? "new-password" : "current-password"}
                   onChange={(e) => setPassword(e.target.value)} />
          </label>

          {registering && <ProfileFields value={details} onChange={setDetails} />}

          {error && <p className="form-error">{error}</p>}
          <button className="primary" type="submit" disabled={busy}>
            {busy ? "Please wait..." : registering ? "Create my account" : "Sign in"}
          </button>
        </form>
      </section>
    </div>
  );
}
