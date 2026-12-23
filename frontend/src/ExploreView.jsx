import { useEffect, useState } from "react";
import { ArrowLeft, Clock, Flame, Plus, Search, Star, AlertTriangle, Check } from "lucide-react";
import { CITIES } from "./ProfileFields";
import { addCartItem, getRestaurantMenu, getRestaurants } from "./api";

const PRICE_OPTIONS = [
  ["", "Any price"],
  ["200", "Under ₹200"],
  ["300", "Under ₹300"],
  ["500", "Under ₹500"],
];

export default function ExploreView({ token, profile, onCartUpdate }) {
  const [city, setCity] = useState(profile?.city || "Bengaluru");
  const [cuisine, setCuisine] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [vegOnly, setVegOnly] = useState(profile?.diet === "veg" || profile?.diet === "jain");
  const [query, setQuery] = useState("");

  const [restaurants, setRestaurants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [selected, setSelected] = useState(null); // restaurant menu object { restaurant, dishes }
  const [menuLoading, setMenuLoading] = useState(false);
  const [toast, setToast] = useState(null); // { ok: bool, text: string }

  const userAllergens = new Set(profile?.allergens || []);

  const showToast = (ok, text) => {
    setToast({ ok, text });
    setTimeout(() => setToast(null), 3200);
  };

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError("");
    getRestaurants({
      city: city || undefined,
      cuisine: cuisine.trim() || undefined,
      veg: vegOnly || undefined,
      max_price: maxPrice || undefined,
    })
      .then((rows) => {
        if (!cancelled) setRestaurants(rows);
      })
      .catch((e) => {
        if (!cancelled) setError(e.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [city, cuisine, vegOnly, maxPrice]);

  const openMenu = async (r) => {
    setMenuLoading(true);
    setError("");
    try {
      const data = await getRestaurantMenu(r.id);
      setSelected(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setMenuLoading(false);
    }
  };

  const addDish = async (dish) => {
    try {
      const updatedCart = await addCartItem(token, dish.id, 1);
      onCartUpdate(updatedCart);
      showToast(true, `Added ${dish.name} to cart`);
    } catch (e) {
      showToast(false, e.message);
    }
  };

  const filteredRestaurants = restaurants.filter((r) =>
    `${r.name} ${r.cuisine}`.toLowerCase().includes(query.trim().toLowerCase())
  );

  // ---------- menu view ----------
  if (selected) {
    const { restaurant, dishes } = selected;
    const closed = !restaurant.is_open || !restaurant.open_now;
    const visibleDishes = dishes.filter((d) =>
      d.name.toLowerCase().includes(query.trim().toLowerCase())
    );

    return (
      <main className="explore">
        <div className="explore-inner">
          <div className="menu-head">
            <button
              className="ghost btn-row"
              onClick={() => {
                setSelected(null);
                setQuery("");
              }}
            >
              <ArrowLeft size={16} /> All restaurants
            </button>
            <div className="explore-search">
              <Search size={16} />
              <input
                value={query}
                placeholder={`Search in ${restaurant.name}...`}
                onChange={(e) => setQuery(e.target.value)}
              />
            </div>
          </div>

          <section className="menu-banner">
            <div>
              <h2>{restaurant.name}</h2>
              <p>
                {restaurant.cuisine} · {restaurant.city} · {"₹".repeat(restaurant.price_band || 2)}
              </p>
            </div>
            <div className="menu-badges">
              <span className="rating-pill">
                <Star size={13} fill="currentColor" /> {restaurant.rating}
              </span>
              <span className={`status-pill ${closed ? "closed" : "open"}`}>
                {closed ? "Closed" : "Open now"}
              </span>
            </div>
          </section>

          {toast && (
            <div className={`explore-toast ${toast.ok ? "ok" : "bad"}`}>
              {toast.ok ? <Check size={15} /> : <AlertTriangle size={15} />}
              <span>{toast.text}</span>
            </div>
          )}

          {visibleDishes.length === 0 ? (
            <div className="empty-card">
              <strong>No matching dishes</strong>
              <p>Try clearing your search box.</p>
            </div>
          ) : (
            <div className="dish-grid">
              {visibleDishes.map((dish) => {
                const hitAllergens = (dish.allergens || []).filter((a) => userAllergens.has(a));
                const dietBlocked =
                  (profile?.diet === "veg" && dish.veg_type !== "veg") ||
                  (profile?.diet === "jain" && (dish.veg_type !== "veg" || !dish.jain_friendly)) ||
                  (profile?.diet === "eggetarian" && dish.veg_type === "nonveg");
                const blocked = closed || hitAllergens.length > 0 || dietBlocked;

                return (
                  <article className={`dish-card ${blocked ? "blocked" : ""}`} key={dish.id}>
                    <div className="dish-top">
                      <span className={`veg-dot ${dish.veg_type}`} title={dish.veg_type} />
                      {dish.jain_friendly && <span className="mini-tag jain">Jain</span>}
                      {dish.spice_level > 0 && (
                        <span className="mini-tag spice">
                          <Flame size={11} /> {dish.spice_level}/5
                        </span>
                      )}
                      <span className="dish-rating">
                        <Star size={11} fill="currentColor" /> {dish.rating}
                      </span>
                    </div>

                    <h3>{dish.name}</h3>

                    {dish.allergens?.length > 0 && (
                      <div className="allergen-row">
                        {dish.allergens.map((a) => (
                          <span
                            key={a}
                            className={`allergen-pill ${userAllergens.has(a) ? "hit" : ""}`}
                          >
                            {a.replace("_", " ")}
                          </span>
                        ))}
                      </div>
                    )}

                    <div className="dish-bottom">
                      <strong className="dish-price">₹{dish.price}</strong>
                      <button
                        className={`add-btn ${blocked ? "warn" : ""}`}
                        onClick={() => addDish(dish)}
                      >
                        <Plus size={14} /> {closed ? "Closed" : blocked ? "Blocked" : "Add"}
                      </button>
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </div>
      </main>
    );
  }

  // ---------- restaurant list view ----------
  return (
    <main className="explore">
      <div className="explore-inner">
        <div className="explore-header">
          <div>
            <h1>Explore restaurants</h1>
            <p>Browse menus manually or switch to Ask Genie anytime — both share the same live cart.</p>
          </div>
          <div className="explore-search">
            <Search size={16} />
            <input
              value={query}
              placeholder="Search restaurant or cuisine..."
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
        </div>

        <div className="filter-bar">
          <select value={city} onChange={(e) => setCity(e.target.value)} aria-label="City">
            <option value="">All cities</option>
            {CITIES.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>

          <input
            className="filter-input"
            value={cuisine}
            placeholder="Cuisine (e.g. Biryani)"
            onChange={(e) => setCuisine(e.target.value)}
          />

          <select value={maxPrice} onChange={(e) => setMaxPrice(e.target.value)} aria-label="Price">
            {PRICE_OPTIONS.map(([val, label]) => (
              <option key={val} value={val}>{label}</option>
            ))}
          </select>

          <button
            type="button"
            className={`chip ${vegOnly ? "on" : ""}`}
            onClick={() => setVegOnly((v) => !v)}
          >
            Veg only
          </button>
        </div>

        {error && <p className="form-error">{error}</p>}

        {loading || menuLoading ? (
          <div className="empty-card">
            <strong>Loading restaurants...</strong>
          </div>
        ) : filteredRestaurants.length === 0 ? (
          <div className="empty-card">
            <strong>No restaurants matched</strong>
            <p>Try clearing a filter or choosing another city.</p>
          </div>
        ) : (
          <div className="rest-grid">
            {filteredRestaurants.map((r) => {
              const open = r.is_open && r.open_now;
              return (
                <button className="rest-card" key={r.id} onClick={() => openMenu(r)}>
                  <div className="rest-card-top">
                    <span className="rest-cuisine">{r.cuisine}</span>
                    <span className="rating-pill">
                      <Star size={12} fill="currentColor" /> {r.rating}
                    </span>
                  </div>
                  <h3>{r.name}</h3>
                  <div className="rest-meta">
                    <span>{r.city}</span>
                    <span>{"₹".repeat(r.price_band || 2)}</span>
                    {r.eta_minutes != null && (
                      <span className="rest-eta">
                        <Clock size={12} /> {r.eta_minutes} min
                      </span>
                    )}
                  </div>
                  <span className={`status-pill ${open ? "open" : "closed"}`}>
                    {open ? "Open now" : "Closed"}
                  </span>
                </button>
              );
            })}
          </div>
        )}
      </div>
    </main>
  );
}