// Food & delivery profile: used in Step 2 of signup and in ProfileModal.

export const CITIES = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune", "Chennai"];

export const LOCALITIES = {
  Bengaluru: ["Koramangala", "Indiranagar", "HSR Layout", "Whitefield", "Jayanagar", "MG Road"],
  Mumbai: ["Bandra West", "Andheri West", "Lower Parel", "Powai", "Dadar", "Colaba"],
  Delhi: ["Connaught Place", "Hauz Khas", "Saket", "Dwarka", "Lajpat Nagar", "Karol Bagh"],
  Hyderabad: ["Banjara Hills", "Jubilee Hills", "Gachibowli", "Madhapur", "Kondapur", "Secunderabad"],
  Pune: ["Koregaon Park", "Baner", "Hinjewadi", "Viman Nagar", "Kothrud", "Aundh"],
  Chennai: ["T. Nagar", "Adyar", "Velachery", "Anna Nagar", "Mylapore", "OMR"],
};

const DIETS = [
  ["veg", "Veg", "Pure vegetarian"],
  ["jain", "Jain", "No onion, garlic, or root veg"],
  ["eggetarian", "Eggetarian", "Veg + eggs"],
  ["nonveg", "Non-veg", "Everything"],
];

const ALLERGENS = [
  "dairy", "gluten", "soy", "peanut", "tree_nut", "egg", "shellfish",
];

const BUDGET_PRESETS = [250, 500, 800, 1200, 1500];

export const EMPTY_PROFILE = {
  city: "",
  address: "",
  diet: "veg",
  allergens: [],
  budget: 500,
};

export default function ProfileFields({ value, onChange }) {
  const set = (field, newValue) => onChange({ ...value, [field]: newValue });
  const localities = LOCALITIES[value.city] || [];

  const toggleAllergen = (name) =>
    set(
      "allergens",
      value.allergens.includes(name)
        ? value.allergens.filter((a) => a !== name)
        : [...value.allergens, name]
    );

  const pickLocality = (area) => {
    const current = (value.address || "").trim();
    if (!current) {
      set("address", area);
    } else if (!current.toLowerCase().includes(area.toLowerCase())) {
      set("address", `${current}, ${area}`);
    }
  };

  return (
    <>
      <span className="field-label">Delivery city</span>
      <div className="chips">
        {CITIES.map((city) => (
          <button
            type="button"
            key={city}
            className={`chip ${value.city === city ? "on" : ""}`}
            onClick={() => set("city", city)}
          >
            {city}
          </button>
        ))}
      </div>

      {localities.length > 0 && (
        <>
          <span className="field-label">Quick pick area ({value.city})</span>
          <div className="chips">
            {localities.map((area) => (
              <button
                type="button"
                key={area}
                className={`chip small ${(value.address || "").toLowerCase().includes(area.toLowerCase()) ? "on" : ""}`}
                onClick={() => pickLocality(area)}
              >
                {area}
              </button>
            ))}
          </div>
        </>
      )}

      <label className="field">
        <span className="field-label">Flat, building, street &amp; landmark</span>
        <input
          required
          value={value.address}
          placeholder="e.g. Flat 302, Green Park Apts, near Metro"
          onChange={(e) => set("address", e.target.value)}
        />
      </label>

      <span className="field-label">Food preference</span>
      <div className="diet-grid">
        {DIETS.map(([key, label, hint]) => (
          <button
            type="button"
            key={key}
            className={`diet-card ${value.diet === key ? "on" : ""}`}
            onClick={() => set("diet", key)}
          >
            <strong>{label}</strong>
            <small>{hint}</small>
          </button>
        ))}
      </div>

      <span className="field-label">Allergies (Genie blocks these automatically)</span>
      <div className="chips">
        <button
          type="button"
          className={`chip small ${value.allergens.length === 0 ? "on" : ""}`}
          onClick={() => set("allergens", [])}
        >
          No allergies
        </button>
        {ALLERGENS.map((name) => (
          <button
            type="button"
            key={name}
            className={`chip small ${value.allergens.includes(name) ? "danger" : ""}`}
            onClick={() => toggleAllergen(name)}
          >
            {name.replace("_", " ")}
          </button>
        ))}
      </div>

      <div className="field">
        <span className="field-label">Usual budget per order: ₹{value.budget}</span>
        <div className="chips">
          {BUDGET_PRESETS.map((amt) => (
            <button
              type="button"
              key={amt}
              className={`chip small ${value.budget === amt ? "on" : ""}`}
              onClick={() => set("budget", amt)}
            >
              ₹{amt}
            </button>
          ))}
        </div>
        <input
          type="range"
          min="150"
          max="2000"
          step="50"
          value={value.budget}
          onChange={(e) => set("budget", Number(e.target.value))}
        />
      </div>
    </>
  );
}
