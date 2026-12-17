import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { api } from "../api";
import Banner from "../components/Banner";

export default function Services({ title = "خدمات" }) {
  const [services, setServices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState(null);
  const [form, setForm] = useState({ target_url: "", quantity: 100 });
  const [submitting, setSubmitting] = useState(false);
  const [msg, setMsg] = useState("");
  const [linkError, setLinkError] = useState("");

  useEffect(() => {
    api("/api/services").then(setServices).catch(() => {}).finally(() => setLoading(false));
  }, []);

  const detectServiceType = (url) => {
    const u = (url || "").toLowerCase();
    if (u.includes("joinc") || u.includes("channel") || u.includes("کانال")) return "channel_member";
    if (u.includes("joing") || u.includes("group") || u.includes("گروه")) return "group_member";
    if (u.includes("reaction") || u.includes("react") || u.includes("واکنش") || u.includes("like")) return "reaction";
    if (u.includes("/p/") || u.includes("post") || u.includes("پست") || u.includes("view") || u.includes("بازدید")) return "post_view";
    return null;
  };

  const validateLink = (url) => {
    if (!url) return "";
    if (!/^https?:\/\//i.test(url)) return "لینک باید با http:// یا https:// شروع شود.";
    return "";
  };

  const handleOrder = async () => {
    setLinkError("");
    const e = validateLink(form.target_url);
    if (e) { setLinkError(e); return; }
    if (!selected) return;
    const ok = window.confirm(`ثبت سفارش خودکار: ${selected.name} — تعداد: 100 — هزینه: ${selected.price_coins} سکه`);
    if (!ok) return;
    setSubmitting(true);
    try {
      await api("/api/orders", { method: "POST", body: JSON.stringify({ service_id: selected.id, target_url: form.target_url, quantity: 100 }) });
      setMsg("سفارش ثبت شد.");
      setSelected(null);
      setForm({ target_url: "", quantity: 100 });
    } catch (err) {
      setMsg(err.message || "خطا");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <Banner placement="services" />
      <motion.h1 initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>{title}</motion.h1>
      {msg && <div className="card" style={{ marginBottom: 12, color: "var(--accent)" }}>{msg}</div>}
      {loading ? (
        <div className="grid">{[1,2,3].map(i => <div key={i} className="card"><div className="skeleton" style={{ width: "60%" }} /></div>)}</div>
      ) : (
        <div className="grid">
          {services.map((s) => (
            <motion.div key={s.id} className="card" whileHover={{ y: -4 }} style={{ cursor: "pointer", border: selected?.id === s.id ? "2px solid var(--accent)" : "" }} onClick={() => setSelected(s)}>
              <h3 style={{ margin: 0 }}>{s.name}</h3>
              <p style={{ color: "var(--muted)", fontSize: 13 }}>{s.description}</p>
              <div style={{ display: "flex", gap: 12, fontSize: 13, marginTop: 8 }}>
                <span>🪙 {s.price_coins}</span>
                <span>💰 {s.price_money}</span>
              </div>
            </motion.div>
          ))}
        </div>
      )}
      {selected && (
        <motion.div className="card" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} style={{ marginTop: 16 }}>
          <h3>ثبت سفارش: {selected.name}</h3>
          <input className="input" placeholder="لینک هدف" value={form.target_url} onChange={(e) => setForm({ ...form, target_url: e.target.value })} />
          {linkError && <div style={{ color: "#ef4444", fontSize: 12, marginTop: 4 }}>{linkError}</div>}
          <div style={{ marginTop: 10 }}>
            <button className="btn" onClick={handleOrder} disabled={submitting}>{submitting ? "در حال ثبت..." : "ثبت سفارش (100 عدد)"}</button>
          </div>
        </motion.div>
      )}
    </div>
  );
}