import { useState } from "react";
import { loginUser } from "../api/ticketingApi";
import { useAuth } from "../auth/AuthContext";
import { useLocation, useNavigate } from "react-router-dom";

export default function Login() {
  const [form, setForm] = useState({ email: "", password: "" });
  const [msg, setMsg] = useState("");
  const { login } = useAuth();
  const navigate = useNavigate();
  const loc = useLocation();

  async function submit(e) {
    e.preventDefault();
    setMsg("Logging in...");

    try {
      const res = await loginUser(form);
      login(res.data);

      const role = (res.data.user?.role || "").toUpperCase();
      if (role === "ADMIN") return navigate("/admin");

      // if redirected from a protected page:
      const from = loc.state?.from;
      if (from) return navigate(from);

      navigate("/me");
    } catch (e2) {
      setMsg(e2?.response?.data?.message || "Login failed");
    }
  }

  return (
    <div className="mx-auto max-w-md rounded-2xl border border-white/10 bg-white/5 p-6">
      <h1 className="text-2xl font-bold">Login</h1>
      <form onSubmit={submit} className="mt-6 grid gap-3">
        <input className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
          placeholder="Email" value={form.email}
          onChange={(e) => setForm((p) => ({ ...p, email: e.target.value }))} />

        <input type="password" className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
          placeholder="Password" value={form.password}
          onChange={(e) => setForm((p) => ({ ...p, password: e.target.value }))} />

        <button className="rounded-lg bg-emerald-500 px-4 py-2 font-semibold text-slate-950 hover:bg-emerald-400">
          Login
        </button>

        {msg && <p className="text-sm text-slate-400">{msg}</p>}
      </form>
    </div>
  );
}