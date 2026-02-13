// src/pages/AdminDashboard.jsx
import { useEffect, useState } from "react";
import {
  listEvents,
  createEvent,
  updateEvent,
  listTicketTypesByEvent,
  createTicketType,
  updateTicketType,
} from "../api/ticketingApi";

function buildISO(date, time) {
  // date: YYYY-MM-DD, time: HH:MM  -> YYYY-MM-DDTHH:MM:00
  if (!date || !time) return "";
  return `${date}T${time}:00`;
}

export default function AdminDashboard() {
  const [events, setEvents] = useState([]);
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [ticketTypes, setTicketTypes] = useState([]);
  const [msg, setMsg] = useState("");

  // Separate date + time fields (more reliable than datetime-local in Chrome)
  const [eventForm, setEventForm] = useState({
    title: "",
    venue: "",
    description: "",
    start_date: "", // YYYY-MM-DD
    start_time: "", // HH:MM
    end_date: "",
    end_time: "",
    is_active: true,
  });

  const [ttForm, setTtForm] = useState({ name: "", price: "", capacity: "" });

  async function refresh() {
    const res = await listEvents(false);
    setEvents(res.data.events || []);
  }

  useEffect(() => {
    refresh().catch(() => setMsg("Failed to load events"));
  }, []);

  async function pickEvent(ev) {
    setSelectedEvent(ev);
    try {
      const tRes = await listTicketTypesByEvent(ev.id);
      setTicketTypes(tRes.data.ticket_types || []);
    } catch (err) {
      setMsg(err?.response?.data?.message || "Failed to load ticket types");
      setTicketTypes([]);
    }
  }

  async function submitEvent(e) {
    e.preventDefault();
    setMsg("");

    if (!eventForm.title.trim()) return setMsg("Title is required.");
    if (!eventForm.start_date || !eventForm.start_time) {
      return setMsg("Start date and start time are required.");
    }

    const start_at = buildISO(eventForm.start_date, eventForm.start_time);

    const endDateProvided = !!eventForm.end_date;
    const endTimeProvided = !!eventForm.end_time;
    let end_at = null;

    // End is optional, but if user provides one part, require both
    if (endDateProvided || endTimeProvided) {
      if (!endDateProvided || !endTimeProvided) {
        return setMsg("End date and end time must both be provided (or leave both empty).");
      }
      end_at = buildISO(eventForm.end_date, eventForm.end_time);
    }

    setMsg("Creating event...");
    try {
      await createEvent({
        title: eventForm.title.trim(),
        venue: eventForm.venue.trim() || null,
        description: eventForm.description.trim() || null,
        start_at,
        end_at,
        is_active: !!eventForm.is_active,
      });

      setEventForm({
        title: "",
        venue: "",
        description: "",
        start_date: "",
        start_time: "",
        end_date: "",
        end_time: "",
        is_active: true,
      });

      setMsg("Event created.");
      await refresh();
    } catch (err) {
      setMsg(err?.response?.data?.message || err?.response?.data?.error || "Failed to create event");
    }
  }

  async function toggleActive() {
    if (!selectedEvent) return;
    setMsg("Updating event...");
    try {
      const res = await updateEvent(selectedEvent.id, {
        is_active: !selectedEvent.is_active,
      });
      setSelectedEvent(res.data.event);
      setMsg("Updated.");
      await refresh();
    } catch (err) {
      setMsg(err?.response?.data?.message || "Failed to update event");
    }
  }

  async function submitTicketType(e) {
    e.preventDefault();
    setMsg("");

    if (!selectedEvent) return setMsg("Select an event first.");
    if (!ttForm.name.trim()) return setMsg("Ticket type name is required.");
    if (ttForm.price === "" || Number(ttForm.price) < 0) return setMsg("Enter a valid price.");
    if (ttForm.capacity === "" || Number(ttForm.capacity) < 0) return setMsg("Enter a valid capacity.");

    setMsg("Adding ticket type...");
    try {
      await createTicketType(selectedEvent.id, {
        name: ttForm.name.trim(),
        price: Number(ttForm.price),
        capacity: Number(ttForm.capacity),
      });

      setTtForm({ name: "", price: "", capacity: "" });
      setMsg("Ticket type added.");

      const tRes = await listTicketTypesByEvent(selectedEvent.id);
      setTicketTypes(tRes.data.ticket_types || []);
    } catch (err) {
      setMsg(err?.response?.data?.message || "Failed to add ticket type");
    }
  }

  async function saveTicketType(tt) {
    setMsg("Saving ticket type...");
    try {
      await updateTicketType(tt.id, {
        price: Number(tt.price),
        capacity: Number(tt.capacity),
      });

      setMsg("Saved.");

      const tRes = await listTicketTypesByEvent(selectedEvent.id);
      setTicketTypes(tRes.data.ticket_types || []);
    } catch (err) {
      setMsg(err?.response?.data?.message || "Failed to update ticket type");
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      {/* LEFT: CREATE EVENT */}
      <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
        <h1 className="text-xl font-bold">Admin Dashboard</h1>
        {msg && <p className="mt-2 text-sm text-slate-400">{msg}</p>}

        <h2 className="mt-6 font-semibold">Create Event</h2>

        <form onSubmit={submitEvent} className="mt-3 grid gap-3">
          <div>
            <label htmlFor="evTitle" className="text-xs text-slate-300">Title</label>
            <input
              id="evTitle"
              className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
              placeholder="Title"
              value={eventForm.title}
              onChange={(e) => setEventForm((p) => ({ ...p, title: e.target.value }))}
              required
            />
          </div>

          <div>
            <label htmlFor="evVenue" className="text-xs text-slate-300">Venue</label>
            <input
              id="evVenue"
              className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
              placeholder="Venue"
              value={eventForm.venue}
              onChange={(e) => setEventForm((p) => ({ ...p, venue: e.target.value }))}
            />
          </div>

          <div>
            <label htmlFor="evDesc" className="text-xs text-slate-300">Description</label>
            <textarea
              id="evDesc"
              className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
              placeholder="Description"
              value={eventForm.description}
              onChange={(e) => setEventForm((p) => ({ ...p, description: e.target.value }))}
            />
          </div>

          {/* Start / End: separate date + time */}
          <div className="grid gap-3 md:grid-cols-2">
            <div>
              <label htmlFor="startDate" className="text-xs text-slate-300">Start Date (required)</label>
              <input
                id="startDate"
                type="date"
                required
                className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
                value={eventForm.start_date}
                onChange={(e) => setEventForm((p) => ({ ...p, start_date: e.target.value }))}
              />
            </div>

            <div>
              <label htmlFor="startTime" className="text-xs text-slate-300">Start Time (required)</label>
              <input
                id="startTime"
                type="time"
                required
                className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
                value={eventForm.start_time}
                onChange={(e) => setEventForm((p) => ({ ...p, start_time: e.target.value }))}
              />
            </div>

            <div>
              <label htmlFor="endDate" className="text-xs text-slate-300">End Date (optional)</label>
              <input
                id="endDate"
                type="date"
                className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
                value={eventForm.end_date}
                onChange={(e) => setEventForm((p) => ({ ...p, end_date: e.target.value }))}
              />
            </div>

            <div>
              <label htmlFor="endTime" className="text-xs text-slate-300">End Time (optional)</label>
              <input
                id="endTime"
                type="time"
                className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
                value={eventForm.end_time}
                onChange={(e) => setEventForm((p) => ({ ...p, end_time: e.target.value }))}
              />
            </div>
          </div>

          <label className="text-sm text-slate-300 flex items-center gap-2">
            <input
              type="checkbox"
              checked={eventForm.is_active}
              onChange={(e) => setEventForm((p) => ({ ...p, is_active: e.target.checked }))}
            />
            Active
          </label>

          <button className="rounded-lg bg-indigo-500 px-4 py-2 font-semibold hover:bg-indigo-400">
            Create
          </button>
        </form>
      </div>

      {/* RIGHT: EVENTS LIST + MANAGE */}
      <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
        <div className="flex items-center justify-between">
          <h2 className="font-semibold">Events</h2>
          <button
            onClick={refresh}
            className="rounded-lg border border-white/10 px-3 py-2 text-sm hover:bg-white/5"
          >
            Refresh
          </button>
        </div>

        <div className="mt-4 space-y-3">
          {events.map((ev) => (
            <button
              key={ev.id}
              onClick={() => pickEvent(ev)}
              className="w-full text-left rounded-xl border border-white/10 bg-slate-950 p-4 hover:bg-white/5"
            >
              <div className="flex justify-between gap-2">
                <div>
                  <div className="font-semibold">{ev.title}</div>
                  <div className="text-xs text-slate-400">{ev.venue || "Venue TBA"}</div>
                </div>
                <span
                  className={`text-xs px-2 py-1 rounded-lg ${
                    ev.is_active ? "bg-emerald-500 text-slate-950" : "bg-slate-700"
                  }`}
                >
                  {ev.is_active ? "ACTIVE" : "INACTIVE"}
                </span>
              </div>
            </button>
          ))}
        </div>

        {selectedEvent && (
          <div className="mt-6">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold">Manage: {selectedEvent.title}</h3>
              <button
                onClick={toggleActive}
                className="rounded-lg border border-white/10 px-3 py-2 text-sm hover:bg-white/5"
              >
                Toggle Active
              </button>
            </div>

            <h4 className="mt-4 font-semibold">Ticket Types</h4>
            <div className="mt-3 space-y-3">
              {ticketTypes.map((tt) => (
                <TicketTypeEditor key={tt.id} tt={tt} onSave={saveTicketType} />
              ))}
            </div>

            <h4 className="mt-6 font-semibold">Add Ticket Type</h4>
            <form
              onSubmit={submitTicketType}
              className="mt-3 grid gap-3 rounded-xl border border-white/10 bg-slate-950 p-4"
            >
              <div>
                <label htmlFor="ttName" className="text-xs text-slate-300">Name</label>
                <input
                  id="ttName"
                  className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
                  placeholder="Name"
                  value={ttForm.name}
                  onChange={(e) => setTtForm((p) => ({ ...p, name: e.target.value }))}
                  required
                />
              </div>

              <div className="grid gap-3 md:grid-cols-2">
                <div>
                  <label htmlFor="ttPrice" className="text-xs text-slate-300">Price</label>
                  <input
                    id="ttPrice"
                    type="number"
                    min="0"
                    step="1"
                    className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
                    placeholder="Price"
                    value={ttForm.price}
                    onChange={(e) => setTtForm((p) => ({ ...p, price: e.target.value }))}
                    required
                  />
                </div>

                <div>
                  <label htmlFor="ttCapacity" className="text-xs text-slate-300">Capacity</label>
                  <input
                    id="ttCapacity"
                    type="number"
                    min="0"
                    step="1"
                    className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
                    placeholder="Capacity"
                    value={ttForm.capacity}
                    onChange={(e) => setTtForm((p) => ({ ...p, capacity: e.target.value }))}
                    required
                  />
                </div>
              </div>

              <button className="rounded-lg bg-emerald-500 px-4 py-2 font-semibold text-slate-950 hover:bg-emerald-400">
                Add
              </button>
            </form>
          </div>
        )}
      </div>
    </div>
  );
}

function TicketTypeEditor({ tt, onSave }) {
  const [price, setPrice] = useState(tt.price);
  const [capacity, setCapacity] = useState(tt.capacity);

  return (
    <div className="rounded-xl border border-white/10 bg-slate-950 p-4">
      <div className="font-semibold">{tt.name}</div>
      <div className="text-xs text-slate-400">Sold/Reserved: {tt.sold_count}</div>

      <div className="mt-3 grid gap-3 md:grid-cols-2">
        <div>
          <label className="text-xs text-slate-300">Price</label>
          <input
            type="number"
            min="0"
            step="1"
            className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2 text-sm"
            value={price}
            onChange={(e) => setPrice(e.target.value)}
          />
        </div>
        <div>
          <label className="text-xs text-slate-300">Capacity</label>
          <input
            type="number"
            min="0"
            step="1"
            className="mt-1 w-full rounded-lg border border-white/10 bg-slate-950 px-3 py-2 text-sm"
            value={capacity}
            onChange={(e) => setCapacity(e.target.value)}
          />
        </div>
      </div>

      <button
        onClick={() => onSave({ ...tt, price, capacity })}
        className="mt-3 rounded-lg border border-white/10 px-3 py-2 text-sm hover:bg-white/5"
      >
        Save
      </button>
    </div>
  );
}