// Right-hand panel: the live cart, and your orders with live status.
import { useEffect, useState } from "react";
import { X } from "lucide-react";
import { cancelOrder, clearCart, getOrders } from "./api";

const STAGES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"];
const STAGE_NAMES = ["Placed", "Accepted", "Cooking", "On the way", "Delivered"];

function Orders({ token }) {
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState("");

  const load = () => getOrders(token).then(setOrders).catch((e) => setError(e.message));

  // Ask Django for the latest status every 4 seconds while this tab is open.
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

  if (!orders.length) return <div className="empty"><span>🛵</span>No orders yet.</div>;

  return (
    <div className="panel-body">
      {error && <p className="form-error">{error}</p>}
      {orders.map((order) => {
        const step = STAGES.indexOf(order.status);
        return (
          <article className="order" key={order.order_id}>
            <div className="row"><strong>{order.restaurant.name}</strong><strong>₹{order.total}</strong></div>
            <small>{order.items.map((i) => `${i.quantity} × ${i.name}`).join(", ")}</small>
            {order.status === "CANCELLED" ? (
              <span className="badge cancelled">Cancelled</span>
            ) : (
              <>
                <div className="progress">
                  {STAGES.map((s, i) => <i key={s} className={i <= step ? "done" : ""} />)}
                </div>
                <span className="badge">{STAGE_NAMES[step]}</span>
              </>
            )}
            {step >= 0 && step < 2 && (
              <button className="link" onClick={() => cancel(order.order_id)}>Cancel order</button>
            )}
          </article>
        );
      })}
    </div>
  );
}

function Cart({ token, cart, budget, busy, onChange, onCheckout }) {
  if (!cart?.items.length) {
    return <div className="empty"><span>🍽️</span>Your cart is empty.<br />Tell Genie what you fancy.</div>;
  }
  const percent = Math.min(100, (cart.total / budget) * 100);
  const over = cart.total > budget;

  return (
    <div className="panel-body">
      {cart.items.map((item) => (
        <div className="cart-item" key={item.dish_id}>
          <span className="qty">{item.quantity}×</span>
          <span className="name">{item.name}</span>
          <span>₹{item.line_total}</span>
        </div>
      ))}
      <div className="row total"><span>Total</span><span>₹{cart.total}</span></div>
      <div className={`budget ${over ? "over" : ""}`}><i style={{ width: `${percent}%` }} /></div>
      <small>{over ? `₹${cart.total - budget} above` : `₹${budget - cart.total} left in`} your ₹{budget} budget</small>
      <button className="primary" disabled={busy} onClick={onCheckout}>Review order</button>
      <button className="link" disabled={busy}
              onClick={() => clearCart(token).then(onChange)}>Empty cart</button>
    </div>
  );
}

export default function SidePanel({ tab, setTab, open, onClose, ...props }) {
  return (
    <aside className={`panel ${open ? "open" : ""}`}>
      <div className="tabs">
        <button className={tab === "cart" ? "on" : ""} onClick={() => setTab("cart")}>Cart</button>
        <button className={tab === "orders" ? "on" : ""} onClick={() => setTab("orders")}>Orders</button>
        <button className="icon panel-close" onClick={onClose} aria-label="Close panel"><X size={18} /></button>
      </div>
      {tab === "cart" ? <Cart {...props} /> : <Orders token={props.token} />}
    </aside>
  );
}
