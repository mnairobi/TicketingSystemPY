import { useState } from "react";
import { registerUser } from "../api/ticketingApi";
import { useAuth } from "../auth/AuthContext";
import { useNavigate } from "react-router-dom";

export default function Register() {
  const [form, setForm] = useState({ username: "", email: "", phone: "", password: "" });
  const [msg, setMsg] = useState("");
  const { login } = useAuth();
  const navigate = useNavigate();

  async function submit(e) {
    e.preventDefault();
    setMsg("Creating account...");

    try {
      const res = await registerUser({
        username: form.username,
        email: form.email,
        phone: form.phone || null,
        password: form.password,
      });

      // if your backend returns access_token on register:
      login(res.data);
      navigate("/me");
    } catch (e2) {
      setMsg(e2?.response?.data?.message || e2?.response?.data?.error || "Register failed");
    }
  }

  return (
    <div className="mx-auto max-w-md rounded-2xl border border-white/10 bg-white/5 p-6">
      <h1 className="text-2xl font-bold">Register</h1>
      <form onSubmit={submit} className="mt-6 grid gap-3">
        <input className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
          placeholder="Username" value={form.username}
          onChange={(e) => setForm((p) => ({ ...p, username: e.target.value }))} />

        <input className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
          placeholder="Email" value={form.email}
          onChange={(e) => setForm((p) => ({ ...p, email: e.target.value }))} />

        <input className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
          placeholder="Phone (optional)" value={form.phone}
          onChange={(e) => setForm((p) => ({ ...p, phone: e.target.value }))} />

        <input type="password" className="rounded-lg border border-white/10 bg-slate-950 px-3 py-2"
          placeholder="Password" value={form.password}
          onChange={(e) => setForm((p) => ({ ...p, password: e.target.value }))} />

        <button className="rounded-lg bg-indigo-500 px-4 py-2 font-semibold hover:bg-indigo-400">
          Register
        </button>

        {msg && <p className="text-sm text-slate-400">{msg}</p>}
      </form>
    </div>
  );
}