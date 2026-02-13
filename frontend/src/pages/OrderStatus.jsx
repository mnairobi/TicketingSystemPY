import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { getOrder, listOrderTickets } from "../api/ticketingApi";

export default function OrderStatus() {
  const { orderId } = useParams();
  const [order, setOrder] = useState(null);
  const [tickets, setTickets] = useState([]);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    let timer = null;

    async function load() {
      try {
        const res = await getOrder(orderId);
        const o = res.data.order;
        setOrder(o);

        if (o.status === "PAID") {
          const t = await listOrderTickets(orderId);
          setTickets(t.data.tickets || []);
          setMsg("Payment confirmed. Tickets loaded.");
          if (timer) clearInterval(timer);
        } else {
          setMsg(`Waiting for payment... (status: ${o.status})`);
        }

        if (["FAILED", "CANCELLED", "EXPIRED"].includes(o.status)) {
          setMsg(`Order ended with status: ${o.status}`);
          if (timer) clearInterval(timer);
        }
      } catch {
        setMsg("Failed to load order");
      }
    }

    load();
    timer = setInterval(load, 4000);

    return () => {
      if (timer) clearInterval(timer);
    };
  }, [orderId]);

  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
      <h1 className="text-xl font-bold">Order #{orderId}</h1>
      {order && (
        <p className="mt-1 text-slate-300">
          Status: <span className="font-semibold">{order.status}</span>
        </p>
      )}
      {msg && <p className="mt-3 text-sm text-slate-400">{msg}</p>}

      {tickets.length > 0 && (
        <div className="mt-6 rounded-xl border border-white/10 bg-slate-950 p-4">
          <div className="font-semibold">Tickets</div>
          <ul className="mt-2 space-y-1 text-sm text-slate-300">
            {tickets.map((t) => (
              <li key={t.id}>
                {t.ticket_code} <span className="text-slate-500">({t.status})</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}