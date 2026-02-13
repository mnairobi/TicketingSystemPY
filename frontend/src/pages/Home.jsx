import { useEffect, useState } from "react";
import { listEvents } from "../api/ticketingApi";
import { Link } from "react-router-dom";

export default function Home() {
  const [events, setEvents] = useState([]);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    (async () => {
      try {
        setMsg("Loading events...");
        const res = await listEvents(true);
        setEvents(res.data.events || []);
        setMsg("");
      } catch (e) {
        setMsg("Failed to load events");
      }
    })();
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold">Events</h1>
      <p className="mt-1 text-slate-300">Choose an event and buy tickets with M-Pesa.</p>
      {msg && <p className="mt-3 text-sm text-slate-400">{msg}</p>}

      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {events.map((ev) => (
          <div key={ev.id} className="rounded-2xl border border-white/10 bg-white/5 p-5">
            <div className="font-semibold">{ev.title}</div>
            <div className="mt-1 text-sm text-slate-300">{ev.venue || "Venue TBA"}</div>
            <div className="mt-1 text-xs text-slate-400">
              {ev.start_at ? new Date(ev.start_at).toLocaleString() : "TBA"}
            </div>

            <div className="mt-4 flex gap-2">
              <Link
                to={`/events/${ev.id}`}
                className="flex-1 text-center rounded-lg border border-white/10 px-3 py-2 text-sm hover:bg-white/5"
              >
                Details
              </Link>
              <Link
                to={`/checkout/${ev.id}`}
                className="flex-1 text-center rounded-lg bg-indigo-500 px-3 py-2 text-sm font-semibold hover:bg-indigo-400"
              >
                Buy
              </Link>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}