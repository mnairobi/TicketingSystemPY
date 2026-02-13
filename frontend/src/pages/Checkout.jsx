import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getEvent, listTicketTypesByEvent, createOrder, initiateMpesaPayment } from "../api/ticketingApi";

function moneyKes(n) {
  const num = Number(n || 0);
  return `KES ${num.toLocaleString()}`;
}

export default function Checkout() {
  const { eventId } = useParams();
  const navigate = useNavigate();

  const [event, setEvent] = useState(null);
  const [types, setTypes] = useState([]);
  const [qty, setQty] = useState({});
  const [customer, setCustomer] = useState({ name: "", phone: "", email: "" });
  const [msg, setMsg] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const [eRes, tRes] = await Promise.all([
          getEvent(eventId),
          listTicketTypesByEvent(eventId),
        ]);
        setEvent(eRes.data.event);
        setTypes(tRes.data.ticket_types || []);
      } catch {
        setMsg("Failed to load checkout details");
      }
    })();
  }, [eventId]);

  const total = useMemo(() => {
    return types.reduce((sum, tt) => {
      const q = Number(qty[tt.id] || 0);
      return sum + q * Number(tt.price || 0);
    }, 0);
  }, [types, qty]);

  async function pay() {
    setMsg("");

    const items = Object.entries(qty)
      .map(([ticket_type_id, quantity]) => ({ ticket_type_id: Number(ticket_type_id), quantity: Number(quantity) }))
      .filter((x) => x.quantity > 0);

    if (!items.length) return setMsg("Select at least one ticket.");
    if (!customer.name || !customer.phone) return setMsg("Enter name and phone.");

    try {
      setMsg("Creating order...");
      const orderRes = await createOrder({
        event_id: Number(eventId),
        customer_name: customer.name,
        customer_phone: customer.phone,
        customer_email: customer.email || null,
        items,
      });

      const orderId = orderRes.data.order.id;

      // store locally so user can revisit even without login
      const raw = localStorage.getItem("recent_order_ids");
      const ids = raw ? JSON.parse(raw) : [];
      const next = [String(orderId), ...ids.filter((x) => x !== String(orderId))].slice(0, 20);
      localStorage.setItem("recent_order_ids", JSON.stringify(next));

      setMsg("Sending STK push...");
      await initiateMpesaPayment({
        order_id: orderId,
        phone: customer.phone,
        transaction_desc: `Tickets: ${event?.title || "Event"}`,
      });

      navigate(`/orders/${orderId}`);
    } catch (e) {
      setMsg(e?.response?.data?.message || e?.response?.data?.error || "Checkout failed");
    }
  }

  if (!event) return <p className="text-sm text-slate-400">{msg || "Loading..."}</p>;

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
        <h1 className="text-xl font-bold">Checkout</h1>
        <p className="mt-1 text-slate-300">{event.title}</p>

        <div className="mt-4 space-y-3">
          {types.map((tt) => (
            <div key={tt.id} className="rounded-xl border border-white/10 bg-slate-950 p-4">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="font-semibold">{tt.name}</div>
                  <div className="text-xs text-slate-400">{moneyKes(tt.price)}</div>
                </div>
                <input
                  type="number"
                  min="0"
                  className="w-20 rounded-lg border border-white/10 bg-slate-950 px-2 py-1 text-sm"
                  value={qty[tt.id] || 0}
                  onChange={(e) => setQty((p) => ({ ...p, [tt.id]: Math.max(0, Number(e.target.value || 0)) }))}
                />
              </div>
            </div>
          ))}
        </div>

        <div className="mt-4 rounded-xl border border-white/10 bg-slate-950 p-4 flex items-center justify-between">
          <span className="text-sm text-slate-300">Total</span>
          <span className="font-semibold">{moneyKes(total)}</span>
        </div>
      </div>

      <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
        <h2 className="text-lg font-semibold">Your details</h2>

        <div className="mt-4 grid gap-3">
          <input
            className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
            placeholder="Full name"
            value={customer.name}
            onChange={(e) => setCustomer((p) => ({ ...p, name: e.target.value }))}
          />
          <input
            className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
            placeholder="Phone (M-Pesa) e.g 2547XXXXXXXX"
            value={customer.phone}
            onChange={(e) => setCustomer((p) => ({ ...p, phone: e.target.value }))}
          />
          <input
            className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
            placeholder="Email (optional)"
            value={customer.email}
            onChange={(e) => setCustomer((p) => ({ ...p, email: e.target.value }))}
          />

          <button
            onClick={pay}
            className="rounded-lg bg-indigo-500 px-4 py-2 font-semibold hover:bg-indigo-400"
          >
            Pay with M-Pesa (STK)
          </button>

          {msg && <p className="text-sm text-slate-400">{msg}</p>}
        </div>
      </div>
    </div>
  );
}