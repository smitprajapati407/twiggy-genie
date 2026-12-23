import { useState } from "react";
import { Eye, EyeOff, ArrowRight, ArrowLeft, ShieldCheck, Sparkles, Clock } from "lucide-react";
import ProfileFields, { EMPTY_PROFILE } from "./ProfileFields";
import { createDemoToken, login, signup } from "./api";

export default function AuthScreen({ onLogin }) {
  const [mode, setMode] = useState("login"); // "login" or "register"
  const [step, setStep] = useState(1);       // 1 = account, 2 = food profile
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [details, setDetails] = useState(EMPTY_PROFILE);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const registering = mode === "register";
  const passwordLongEnough = password.length >= 8;

  const switchMode = (nextMode) => {
    setMode(nextMode);
    setStep(1);
    setError("");
  };

  const goToStep2 = () => {
    setError("");
    if (!username.trim()) return setError("Please choose a username.");
    if (!passwordLongEnough) return setError("Password must be at least 8 characters.");
    setStep(2);
  };

  const submit = async (event) => {
    event.preventDefault();
    setError("");

    if (registering && step === 1) {
      goToStep2();
      return;
    }

    if (registering) {
      if (!details.city) return setError("Please pick your delivery city.");
      if (!details.address.trim()) return setError("Please enter your delivery address.");
    }

    setBusy(true);
    try {
      const data = registering
        ? await signup({ username: username.trim(), password, ...details })
        : await login(username.trim(), password);
      onLogin(data.token);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const tryDemo = async () => {
    setError("");
    setBusy(true);
    try {
      const data = await createDemoToken({
        diet: "veg",
        allergens: ["peanut"],
        city: "Bengaluru",
        budget: 500,
      });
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
        <div className="logo">
          <span className="logo-mark">T</span> twiggy<b>genie</b>
        </div>
        <h1>
          Order in plain words.
          <br />
          <span>Safe every single time.</span>
        </h1>
        <p>
          Tell Genie what you're craving, your budget, and how fast you need it.
          Every dish is checked against your diet and allergies in code before it reaches your cart.
        </p>

        <div className="hero-points">
          <div><ShieldCheck size={18} /> Diet &amp; allergen guardrails enforced on the server</div>
          <div><Clock size={18} /> Real ETA calculated from prep time &amp; distance</div>
          <div><Sparkles size={18} /> Always previews your order and waits for your yes</div>
        </div>
      </section>

      <section className="auth-side">
        <form className="auth-card" onSubmit={submit}>
          <div className="tabs">
            <button type="button" className={!registering ? "on" : ""} onClick={() => switchMode("login")}>
              Sign in
            </button>
            <button type="button" className={registering ? "on" : ""} onClick={() => switchMode("register")}>
              Create account
            </button>
          </div>

          {registering && (
            <div className="step-bar">
              <div className="step-meta">
                <span>Step {step} of 2</span>
                <span>{step === 1 ? "Account details" : "Delivery & safety profile"}</span>
              </div>
              <div className="step-track">
                <i style={{ width: step === 1 ? "50%" : "100%" }} />
              </div>
            </div>
          )}

          {(!registering || step === 1) && (
            <>
              <label className="field">
                <span className="field-label">Username</span>
                <input
                  required
                  value={username}
                  autoComplete="username"
                  placeholder="e.g. aarav_sharma"
                  onChange={(e) => setUsername(e.target.value)}
                />
              </label>

              <label className="field">
                <span className="field-label">Password</span>
                <div className="password-wrap">
                  <input
                    required
                    type={showPassword ? "text" : "password"}
                    value={password}
                    autoComplete={registering ? "new-password" : "current-password"}
                    placeholder={registering ? "At least 8 characters" : "Enter your password"}
                    onChange={(e) => setPassword(e.target.value)}
                  />
                  <button
                    type="button"
                    className="eye-btn"
                    onClick={() => setShowPassword((s) => !s)}
                    aria-label={showPassword ? "Hide password" : "Show password"}
                  >
                    {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
                  </button>
                </div>
                {registering && (
                  <small className={`hint ${passwordLongEnough ? "ok" : ""}`}>
                    {passwordLongEnough ? "✓ Looks good" : "Use 8+ characters (avoid common words)"}
                  </small>
                )}
              </label>
            </>
          )}

          {registering && step === 2 && (
            <div className="step2-scroll">
              <ProfileFields value={details} onChange={setDetails} />
            </div>
          )}

          {error && <p className="form-error">{error}</p>}

          {registering && step === 1 ? (
            <button className="primary btn-row" type="button" onClick={goToStep2}>
              Continue to food profile <ArrowRight size={17} />
            </button>
          ) : registering && step === 2 ? (
            <div className="step-actions">
              <button className="ghost btn-row" type="button" onClick={() => setStep(1)}>
                <ArrowLeft size={16} /> Back
              </button>
              <button className="primary" type="submit" disabled={busy}>
                {busy ? "Creating..." : "Create my account"}
              </button>
            </div>
          ) : (
            <button className="primary" type="submit" disabled={busy}>
              {busy ? "Signing in..." : "Sign in"}
            </button>
          )}

          {!registering && (
            <button type="button" className="demo-btn" disabled={busy} onClick={tryDemo}>
              Try instant demo (Veg · No peanuts · Bengaluru)
            </button>
          )}
        </form>
      </section>
    </div>
  );
}
