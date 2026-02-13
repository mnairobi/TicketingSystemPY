import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const role = (user?.role || "").toUpperCase();

  const linkClass = ({ isActive }) =>
    `text-sm ${isActive ? "text-white" : "text-slate-300 hover:text-white"}`;

  return (
    <header className="border-b border-white/10 bg-slate-950/80 backdrop-blur">
      <div className="mx-auto max-w-6xl px-4 py-4 flex items-center justify-between">
        <Link to="/" className="font-semibold">Ticketing</Link>

        <nav className="flex items-center gap-4">
          <NavLink to="/" className={linkClass}>Events</NavLink>

          {user && <NavLink to="/me" className={linkClass}>My Tickets</NavLink>}
          {user && role === "ADMIN" && <NavLink to="/admin" className={linkClass}>Admin</NavLink>}

          {!user ? (
            <>
              <NavLink to="/register" className={linkClass}>Register</NavLink>
              <NavLink to="/login" className={linkClass}>Login</NavLink>
            </>
          ) : (
            <button
              onClick={() => { logout(); navigate("/"); }}
              className="rounded-lg bg-rose-500 px-3 py-2 text-sm font-semibold text-slate-950 hover:bg-rose-400"
            >
              Logout
            </button>
          )}
        </nav>
      </div>
    </header>
  );
}