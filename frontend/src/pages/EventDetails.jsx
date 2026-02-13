import { useEffect, useState } from "react";
import { getEvent, listTicketTypesByEvent } from "../api/ticketingApi";
import { Link, useParams } from "react-router-dom";

export default function EventDetails() {
  const { eventId } = useParams();
  const [event, setEvent] = useState(null);
  const [types, setTypes] = useState([]);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    (async () => {
      try {
        setMsg("Loading...");
        const [eRes, tRes] = await Promise.all([
          getEvent(eventId),
          listTicketTypesByEvent(eventId),
        ]);
        setEvent(eRes.data.event);
        setTypes(tRes.data.ticket_types || []);
        setMsg("");
      } catch (e) {
        setMsg("Failed to load event");
      }
    })();
  }, [eventId]);

  if (msg) return <p className="text-sm text-slate-400">{msg}</p>;
  if (!event) return null;

  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">{event.title}</h1>
          <p className="mt-1 text-slate-300">{event.venue || "Venue TBA"}</p>
          <p className="mt-1 text-xs text-slate-400">
            {event.start_at ? new Date(event.start_at).toLocaleString() : "TBA"}
          </p>
        </div>

        <Link
          to={`/checkout/${event.id}`}
          className="rounded-lg bg-indigo-500 px-4 py-2 text-sm font-semibold hover:bg-indigo-400"
        >
          Buy tickets
        </Link>
      </div>

      <p className="mt-4 text-slate-300">{event.description || ""}</p>

      <h2 className="mt-6 font-semibold">Ticket Types</h2>
      <div className="mt-3 space-y-3">
        {types.map((tt) => (
          <div key={tt.id} className="rounded-xl border border-white/10 bg-slate-950 p-4">
            <div className="flex items-center justify-between">
              <div>
                <div className="font-semibold">{tt.name}</div>
                <div className="text-xs text-slate-400">
                  Price: {tt.price} • Capacity: {tt.capacity} • Sold/Reserved: {tt.sold_count}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}