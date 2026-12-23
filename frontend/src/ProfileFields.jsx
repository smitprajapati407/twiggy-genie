// The food profile: used both when registering and when editing later.

export const CITIES = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune", "Chennai"];
const DIETS = [
  ["veg", "🥦 Veg"],
  ["jain", "🪷 Jain"],
  ["eggetarian", "🥚 Egg"],
  ["nonveg", "🍗 Non-veg"],
];
const ALLERGENS = ["dairy", "gluten", "soy", "peanut", "tree_nut", "egg", "shellfish"];

export const EMPTY_PROFILE = {
  city: "", address: "", diet: "veg", allergens: [], budget: 500,
};

export default function ProfileFields({ value, onChange }) {
  const set = (field, newValue) => onChange({ ...value, [field]: newValue });

  const toggleAllergen = (name) =>
    set("allergens", value.allergens.includes(name)
      ? value.allergens.filter((a) => a !== name)
      : [...value.allergens, name]);

  return (
    <>
      <span className="field-label">Delivery city</span>
      <div className="chips">
        {CITIES.map((city) => (
          <button type="button" key={city}
                  className={`chip ${value.city === city ? "on" : ""}`}
                  onClick={() => set("city", city)}>
            {city}
          </button>
        ))}
      </div>

      <label className="field">
        <span className="field-label">Delivery address</span>
        <input required value={value.address} placeholder="Flat, street, area"
               onChange={(e) => set("address", e.target.value)} />
      </label>

      <span className="field-label">I eat</span>
      <div className="chips">
        {DIETS.map(([key, label]) => (
          <button type="button" key={key}
                  className={`chip ${value.diet === key ? "on" : ""}`}
                  onClick={() => set("diet", key)}>
            {label}
          </button>
        ))}
      </div>

      <span className="field-label">Allergies (Genie will never add these)</span>
      <div className="chips">
        {ALLERGENS.map((name) => (
          <button type="button" key={name}
                  className={`chip small ${value.allergens.includes(name) ? "danger" : ""}`}
                  onClick={() => toggleAllergen(name)}>
            {name.replace("_", " ")}
          </button>
        ))}
      </div>

      <label className="field">
        <span className="field-label">Usual budget: ₹{value.budget}</span>
        <input type="range" min="100" max="2000" step="50" value={value.budget}
               onChange={(e) => set("budget", Number(e.target.value))} />
      </label>
    </>
  );
}
