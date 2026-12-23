import { useState } from "react";
import { X } from "lucide-react";
import ProfileFields from "./ProfileFields";
import { saveProfile } from "./api";

export default function ProfileModal({ token, profile, onSaved, onClose }) {
  const [details, setDetails] = useState({
    city: profile.city, address: profile.address, diet: profile.diet,
    allergens: profile.allergens, budget: profile.budget,
  });
  const [error, setError] = useState("");

  const submit = async (event) => {
    event.preventDefault();
    if (!details.city) return setError("Please pick your delivery city.");
    try {
      onSaved(await saveProfile(token, details));
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="modal-back">
      <form className="auth-card modal" onSubmit={submit}>
        <div className="modal-head">
          <h2>Your food profile</h2>
          <button type="button" className="icon" onClick={onClose} aria-label="Close"><X size={18} /></button>
        </div>
        <ProfileFields value={details} onChange={setDetails} />
        {error && <p className="form-error">{error}</p>}
        <button className="primary" type="submit">Save</button>
      </form>
    </div>
  );
}
