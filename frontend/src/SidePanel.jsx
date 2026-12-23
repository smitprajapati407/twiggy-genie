// Right-hand panel: live cart and labeled step-by-step order tracker.
import { useEffect, useState } from "react";
import { X, Check, MapPin, Clock, Trash2, ShoppingBag, Receipt } from "lucide-react";
import { cancelOrder, clearCart, getOrders } from "./api";

const STAGES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"];
const STAGE_LABELS = {
  PLACED: "Order placed",
  ACCEPTED: "Restaurant accepted",
  PREPARING: "Preparing your food",
  OUT_FOR_DELIVERY: "Out for delivery",
  DELIVERED: "Delivered",
};

function Orders({ token }) {
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState("");

  const load = () => getOrders(token).then(setOrders).catch((e) => setError(e.message));

  useEffect(() => {
    load();
    const timer = setInterval(load, 4000);
    return () => clearInterval(timer);
  }, [token]);

  const cancel = async (id) => {
    setError("");
    await cancelOrder(token, id).catch((e) => setError(e.message));
    load();
  };

  if (!orders.length) {
    return (
      <div className="empty-card">
        <Receipt size={32} />
        <strong>No orders yet</strong>
        <p>Once you place an order, live tracking will show up here.</p>
      </div>
    );
  }

  return (
    <div className="panel-body">
      {error && <p className="form-error">{error}</p>}
      {orders.map((order) => {
        const step = STAGES.indexOf(order.status);
        const cancelled = order.status === "CANCELLED";
        const canCancel = step >= 0 && step < 2;

        return (
          <article className="order-card" key={order.order_id}>
            <div className="order-head">
              <div>
                <strong>{order.restaurant.name}</strong>
                <small>Order #{order.order_id}</small>
              </div>
              <span className="order-price">₹{order.total}</span>
            </div>

            <div className="order-items">
              {order.items.map((i) => `${i.quantity}× ${i.name}`).join(" · ")}
            </div>

            {order.delivery_address && (
              <div className="order-meta">
                <MapPin size={13} />
                <span>{order.delivery_address}</span>
              </div>
            )}

            {order.eta_minutes && !cancelled && order.status !== "DELIVERED" && (
              <div className="order-meta eta">
                <Clock size={13} />
                <span>Est. arrival: ~{order.eta_minutes} min</span>
              </div>
            )}

            {cancelled ? (
              <span className="badge cancelled">Cancelled</span>
            ) : (
              <div className="stepper">
                {STAGES.map((stage, i) => {
                  const done = i < step || order.status === "DELIVERED";
                  const active = i === step && order.status !== "DELIVERED";
                  return (
                    <div
                      key={stage}
                      className={`step-item ${done ? "done" : ""} ${active ? "active" : ""}`}
                    >
                      <span className="step-dot">
                        {done ? <Check size={11} strokeWidth={3} /> : i + 1}
                      </span>
                      <span className="step-label">{STAGE_LABELS[stage]}</span>
                    </div>
                  );
                })}
              </div>
            )}

            {canCancel && (
              <button className="cancel-btn" onClick={() => cancel(order.order_id)}>
                Cancel order
              </button>
            )}
          </article>
        );
      })}
    </div>
  );
}

function Cart({ token, cart, budget, busy, onChange, onCheckout }) {
  if (!cart?.items?.length) {
    return (
      <div className="empty-card">
        <ShoppingBag size={32} />
        <strong>Your cart is empty</strong>
        <p>Ask Genie for something spicy, sweet, or quick to fill it up.</p>
      </div>
    );
  }

  const itemCount = cart.items.reduce((sum, i) => sum + i.quantity, 0);
  const percent = Math.min(100, (cart.total / Math.max(budget, 1)) * 100);
  const overBudget = cart.total > budget;
  const largeOrder = cart.total > 2000;

  return (
    <div className="panel-body">
      <div className="cart-summary-pill">
        <span>{itemCount} {itemCount === 1 ? "item" : "items"} in cart</span>
        <button
          className="clear-mini"
          disabled={busy}
          onClick={() => clearCart(token).then(onChange)}
        >
          <Trash2 size={13} /> Clear
        </button>
      </div>

      <div className="cart-list">
        {cart.items.map((item) => (
          <div className="cart-item" key={item.dish_id}>
            <span className="qty">{item.quantity}×</span>
            <div className="cart-item-info">
              <span className="name">{item.name}</span>
              <small>₹{item.unit_price} each</small>
            </div>
            <strong className="line-total">₹{item.line_total}</strong>
          </div>
        ))}
      </div>

      <div className="budget-box">
        <div className="row total">
          <span>Item total</span>
          <span>₹{cart.total}</span>
        </div>
        <div className={`budget ${overBudget ? "over" : ""}`}>
          <i style={{ width: `${percent}%` }} />
        </div>
        <small className={overBudget ? "budget-warn" : "budget-ok"}>
          {overBudget
            ? `₹${cart.total - budget} above your ₹${budget} budget`
            : `₹${budget - cart.total} left in your ₹${budget} budget`}
        </small>
      </div>

      {largeOrder && (
        <div className="large-note">
          Above ₹2,000 — Genie will ask you to confirm twice before placing.
        </div>
      )}

      <button className="primary" disabled={busy} onClick={onCheckout}>
        Preview &amp; checkout
      </button>
    </div>
  );
}

export default function SidePanel({ tab, setTab, open, onClose, ...props }) {
  const count = props.cart?.items?.reduce((sum, i) => sum + i.quantity, 0) || 0;

  return (
    <aside className={`panel ${open ? "open" : ""}`}>
      <div className="tabs">
        <button className={tab === "cart" ? "on" : ""} onClick={() => setTab("cart")}>
          Cart {count > 0 ? `(${count})` : ""}
        </button>
        <button className={tab === "orders" ? "on" : ""} onClick={() => setTab("orders")}>
          Orders
        </button>
        <button className="icon panel-close" onClick={onClose} aria-label="Close panel">
          <X size={18} />
        </button>
      </div>
      {tab === "cart" ? <Cart {...props} /> : <Orders token={props.token} />}
    </aside>
  );
}
