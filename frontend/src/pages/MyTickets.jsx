// src/pages/MyTickets.jsx
import { useEffect, useState } from "react";
import { claimOrder, getMyOrders, getOrder } from "../api/ticketingApi";

export default function MyTickets() {
  const [orders, setOrders] = useState([]);
  const [msg, setMsg] = useState("");

  const [claim, setClaim] = useState({
    order_id: "",
    phone: "",
    email: "",
    mpesa_receipt_number: "",
  });

  const [recentGuestOrders, setRecentGuestOrders] = useState([]);

  async function loadMyOrders() {
    try {
      setMsg("Loading your tickets...");
      const res = await getMyOrders();
      setOrders(res.data.orders || []);
      setMsg("");
    } catch (e) {
      setMsg("Could not load account tickets (backend /me routes missing or auth issue).");
    }
  }

  async function loadRecentGuestOrders() {
    const raw = localStorage.getItem("recent_order_ids");
    const ids = raw ? JSON.parse(raw) : [];
    const out = [];

    for (const id of ids.slice(0, 10)) {
      try {
        const r = await getOrder(id);
        out.push(r.data.order);
      } catch {
        // ignore
      }
    }
    setRecentGuestOrders(out);
  }

  useEffect(() => {
    loadMyOrders();
    loadRecentGuestOrders();
  }, []);

  async function submitClaim(e) {
    e.preventDefault();
    setMsg("Claiming order...");

    try {
      await claimOrder({
        order_id: Number(claim.order_id),
        phone: claim.phone || null,
        email: claim.email || null,
        mpesa_receipt_number: claim.mpesa_receipt_number,
      });

      setMsg("Order claimed successfully.");
      setClaim({ order_id: "", phone: "", email: "", mpesa_receipt_number: "" });
      await loadMyOrders();
    } catch (e2) {
      setMsg(e2?.response?.data?.error || e2?.response?.data?.message || "Claim failed");
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      {/* LEFT: MY TICKETS (hide order numbers) */}
      <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
        <h1 className="text-xl font-bold">My Tickets</h1>
        {msg && <p className="mt-2 text-sm text-slate-400">{msg}</p>}

        <div className="mt-4 space-y-3">
          {orders.map((o) => (
            <div key={o.id} className="rounded-xl border border-white/10 bg-slate-950 p-4">
              {/* Only show items */}
              {o.items?.length > 0 ? (
                <div className="space-y-2 text-sm text-slate-200">
                  {o.items.map((it, idx) => (
                    <div key={`${o.id}-${idx}`} className="flex items-center justify-between gap-3">
                      <span className="font-medium">
                        {(it.ticket_type_name || `TicketType#${it.ticket_type_id}`)} × {it.quantity}
                      </span>
                      {/* optional: show line total; remove if you want */}
                      <span className="text-slate-400">{it.line_total}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-slate-400">No ticket items found for this purchase.</p>
              )}
            </div>
          ))}

          {!orders.length && (
            <p className="text-sm text-slate-400">No tickets linked to your account yet.</p>
          )}
        </div>
      </div>

      {/* RIGHT: CLAIM ORDER + RECENT GUEST */}
      <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
        <h2 className="text-lg font-semibold">Claim Guest Order</h2>
        <p className="mt-1 text-sm text-slate-300">
          Enter your order id + phone/email used + M-Pesa receipt number.
        </p>

        <form onSubmit={submitClaim} className="mt-4 grid gap-3">
          <input
            className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
            placeholder="Order ID (e.g. 12)"
            value={claim.order_id}
            onChange={(e) => setClaim((p) => ({ ...p, order_id: e.target.value }))}
          />

          <input
            className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
            placeholder="Phone used on order (optional if using email)"
            value={claim.phone}
            onChange={(e) => setClaim((p) => ({ ...p, phone: e.target.value }))}
          />

          <input
            className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
            placeholder="Email used on order (optional if using phone)"
            value={claim.email}
            onChange={(e) => setClaim((p) => ({ ...p, email: e.target.value }))}
          />

          <input
            className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
            placeholder="M-Pesa Receipt Number (e.g. QAB12XYZ34)"
            value={claim.mpesa_receipt_number}
            onChange={(e) => setClaim((p) => ({ ...p, mpesa_receipt_number: e.target.value }))}
          />

          <button className="rounded-lg bg-indigo-500 px-4 py-2 font-semibold hover:bg-indigo-400">
            Claim Order
          </button>
        </form>

        <h3 className="mt-8 font-semibold">Recent Guest Orders (this device)</h3>
        <div className="mt-3 space-y-3">
          {recentGuestOrders.map((o) => (
            <div key={o.id} className="rounded-xl border border-white/10 bg-slate-950 p-4">
              <div className="font-semibold">Order #{o.id}</div>
              <div className="text-xs text-slate-400">
                Status: {o.status} • Total: {o.total_amount}
              </div>
            </div>
          ))}

          {!recentGuestOrders.length && (
            <p className="text-sm text-slate-400">No guest orders found on this device.</p>
          )}
        </div>
      </div>
    </div>
  );
}