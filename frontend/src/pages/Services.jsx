import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { api } from "../api";

const serviceIcons = { channel_member: "📢", group_member: "👥", post_view: "👁️", reaction: "❤️" };

function normalizeLink(url) {
  return (url || "").trim().replace(/\s+/g, "");
}
function isValidLink(url) {
  const u = normalizeLink(url).toLowerCase();
  if (!u) return false;
  if (/^https?:\/\//.test(u)) return true;
  if (/(rubika|t\.me|telegram|joinc|joing|\/p\/)/.test(u)) return true;
  if (/^[a-z0-9_\-]{3,}$/i.test(u)) return true;
  return false;
}
function detectServiceType(url) {
  const u = (url || "").toLowerCase();
  if (/joinc|channel|کانال|عضو.*کانال/.test(u)) return "channel_member";
  if (/joing|group|گروه|عضو.*گروه/.test(u)) return "group_member";
  if (/reaction|react|واکنش|like|لایک/.test(u)) return "reaction";
  if (/\/p\/|post|پست|view|بازدید|\/post\//.test(u)) return "post_view";
  if (/joinc/.test(u)) return "channel_member";
  if (/joing/.test(u)) return "group_member";
  return null;
}

export default function Services({ title = "مرکز خدمات" }) {
  const [services, setServices] = useState([]);
  const [selected, setSelected] = useState(null);
  const [url, setUrl] = useState("");
  const [qty, setQty] = useState(100);
  const [pay, setPay] = useState("coins");
  const [city, setCity] = useState("");
  const [region, setRegion] = useState("");
  const [discount, setDiscount] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);

  const [autoUrl, setAutoUrl] = useState("");
  const [autoMsg, setAutoMsg] = useState("");
  const [autoErr, setAutoErr] = useState("");
  const [autoLoading, setAutoLoading] = useState(false);

  useEffect(() => { api("/api/services").then(setServices).catch(() => {}); }, []);

  const order = async () => {
    if (!localStorage.getItem("token")) { setErr("برای ثبت سفارش ابتدا وارد شوید."); return; }
    setMsg(""); setErr(""); setLoading(true);
    try {
      const r = await api("/api/orders", { method: "POST", body: JSON.stringify({ service_id: selected.id, target_url: url, quantity: qty, pay_with: pay, city, region, discount_code: discount }) });
      if (r.payment_url) { window.location.href = r.payment_url; return; }
      setMsg(`سفارش #${r.id} با موفقیت ثبت شد 🎉`);
      setSelected(null); setUrl("");
    } catch (e) { setErr(e.message); }
    setLoading(false);
  };

  const autoOrder = async (link) => {
    const value = normalizeLink(link);
    if (!localStorage.getItem("token")) { setAutoErr("برای ثبت سفارش ابتدا وارد شوید."); return; }
    if (!value) { setAutoErr("لینک را وارد کنید"); return; }
    if (!isValidLink(value)) { setAutoErr("لینک نامعتبر است. لینک کامل یا شناسه را وارد کنید."); return; }
    const type = detectServiceType(value);
    const svc = services.find((s) => s.type === type);
    if (!svc) { setAutoErr("نوع خدمت از روی لینک تشخیص داده نشد. از فرم دستی استفاده کنید."); return; }
    const ok = window.confirm(`ثبت سفارش خودکار:\n${svc.name}\nتعداد: 100\nهزینه: ${svc.price_coins * 100} سکه\n\nآیا تایید می‌کنید؟`);
    if (!ok) return;
    setAutoLoading(true); setAutoErr(""); setAutoMsg("");
    try {
      const r = await api("/api/orders", { method: "POST", body: JSON.stringify({ service_id: svc.id, target_url: value, quantity: 100, pay_with: "coins" }) });
      if (r.payment_url) { window.location.href = r.payment_url; return; }
      setAutoMsg(`سفارش #${r.id} (${svc.name}) به صورت خودکار ثبت شد 🎉`);
      setAutoUrl("");
    } catch (e) { setAutoErr(e.message); }
    setAutoLoading(false);
  };

  const cost = selected ? (pay === "coins" ? selected.price_coins * qty : selected.price_money * qty) : 0;

  return (
    <div>
      <motion.h1 initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>{title}</motion.h1>

      <motion.div className="card" initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ marginBottom: 16, background: "rgba(99,102,241,0.08)" }}>
        <h3 style={{ marginTop: 0 }}>ثبت خودکار با جایگذاری لینک</h3>
        <p style={{ color: "var(--muted)", fontSize: 13, marginTop: 4 }}>لینک کانال/گروه/پست را جایگذاری کنید؛ نوع خدمت تشخیص داده می‌شود و سفارش با ۱۰۰ عدد و پرداخت با سکه ثبت می‌شود.</p>
        <p style={{ color: "var(--muted)", fontSize: 12, marginTop: 2 }}>نحوه اتصال: لینک باید شامل joinc (کانال)، joing (گروه)، /p/ (پست) یا واژه‌های کانال/گروه/پست/واکنش باشد. در غیر این صورت از فرم دستی استفاده کنید.</p>
        <div className="row" style={{ gap: 8, marginTop: 8 }}>
          <input className="input" placeholder="لینک را اینجا جایگذاری کنید..." value={autoUrl} onChange={(e) => setAutoUrl(e.target.value)} onPaste={(e) => {
            const text = e.clipboardData.getData("text");
            if (text) { e.preventDefault(); setAutoUrl(text); autoOrder(text); }
          }} />
          <button className="btn" onClick={() => autoOrder(autoUrl)} disabled={autoLoading || !autoUrl.trim()}>{autoLoading ? "در حال ثبت..." : "ثبت خودکار"}</button>
        </div>
        {autoMsg && <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ color: "var(--ok)", marginTop: 10 }}>{autoMsg}</motion.p>}
        {autoErr && <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ color: "var(--err)", marginTop: 10 }}>{autoErr}</motion.p>}
      </motion.div>

      <AnimatePresence mode="wait">
        {!selected ? (
          <motion.div key="grid" className="grid" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            {services.map((s, i) => (
              <motion.div key={s.id} className="card" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.07 }} whileHover={{ y: -6, boxShadow: "0 16px 48px rgba(99,102,241,0.25)" }} style={{ cursor: "pointer" }} onClick={() => setSelected(s)}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <span style={{ fontSize: 32 }}>{serviceIcons[s.type] || "⚡"}</span>
                  <span className="badge ok">فعال</span>
                </div>
                <h3 style={{ marginTop: 10 }}>{s.name}</h3>
                <p style={{ color: "var(--muted)", fontSize: 13 }}>{s.description}</p>
                <div style={{ display: "flex", gap: 14, marginTop: 12, fontSize: 13 }}>
                  <span>🪙 {s.price_coins}</span>
                  <span>💰 {s.price_money}</span>
                </div>
                <button className="btn" style={{ marginTop: 12, width: "100%" }}>انتخاب</button>
              </motion.div>
            ))}
          </motion.div>
        ) : (
          <motion.div key="form" className="card" initial={{ opacity: 0, scale: 0.96 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.96 }} style={{ maxWidth: 560 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 12 }}>
              <span style={{ fontSize: 32 }}>{serviceIcons[selected.type]}</span>
              <h2 style={{ margin: 0 }}>{selected.name}</h2>
            </div>
            <input className="input" placeholder="لینک کانال / پست / گروه" value={url} onChange={e => setUrl(e.target.value)} />
            <input className="input" type="number" placeholder="تعداد" value={qty} onChange={e => setQty(+e.target.value)} />
            <div className="row" style={{ gap: 8 }}>
              <input className="input" placeholder="شهر (اختیاری)" value={city} onChange={e => setCity(e.target.value)} />
              <input className="input" placeholder="منطقه (اختیاری)" value={region} onChange={e => setRegion(e.target.value)} />
            </div>
            <input className="input" placeholder="کد تخفیف (اختیاری)" value={discount} onChange={e => setDiscount(e.target.value)} />
            <div className="row" style={{ margin: "10px 0" }}>
              {["coins", "money", "online"].map(p => (
                <motion.label key={p} whileTap={{ scale: 0.97 }} style={{ display: "flex", alignItems: "center", gap: 6, cursor: "pointer", padding: "8px 14px", borderRadius: 10, border: `1px solid ${pay === p ? "var(--accent)" : "var(--border)"}`, background: pay === p ? "rgba(99,102,241,0.12)" : "transparent" }}>
                  <input type="radio" checked={pay === p} onChange={() => setPay(p)} style={{ display: "none" }} />
                  {p === "coins" ? "🪙 سکه" : p === "money" ? "💰 پول" : "💳 آنلاین"}
                </motion.label>
              ))}
            </div>
            <motion.div key={cost} initial={{ scale: 0.9 }} animate={{ scale: 1 }} style={{ fontSize: 18, fontWeight: 700, margin: "12px 0", color: "var(--accent)" }}>
              هزینه: {cost} {pay === "coins" ? "سکه" : "تومان"}
            </motion.div>
            <div className="row">
              <button className="btn" onClick={order} disabled={loading || !url}>{loading ? "در حال ثبت..." : "ثبت سفارش"}</button>
              <button className="btn secondary" onClick={() => setSelected(null)}>لغو</button>
            </div>
            {msg && <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ color: "var(--ok)", marginTop: 10 }}>{msg}</motion.p>}
            {err && <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ color: "var(--err)", marginTop: 10 }}>{err}</motion.p>}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}