import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../api";
import LogoMark from "../components/LogoMark";
import Banner from "../components/Banner";

function AnimatedNumber({ value }) {
  return (
    <motion.span key={value} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>
      {value}
    </motion.span>
  );
}

export default function Home() {
  const [services, setServices] = useState([]);
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    Promise.all([api("/api/services"), api("/api/orders")])
      .then(([s, o]) => { setServices(s); setOrders(o); })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);
  const active = orders.filter(o => o.status === "processing" || o.status === "pending").length;
  const completed = orders.filter(o => o.status === "completed").length;
  const failed = orders.filter(o => o.status === "failed").length;

  return (
    <div>
      <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} style={{ marginBottom: 20, display: "flex", alignItems: "center", gap: 14 }}>
        <LogoMark size={52} letter="R" />
        <div>
          <h1 style={{ margin: 0 }}>خوش آمدید 👋</h1>
          <p style={{ color: "var(--muted)", margin: 0 }}>خدمات افزایش تعامل روبیکا با سیستم خودکار</p>
        </div>
      </motion.div>

      <Banner placement="home" />

      <div className="grid" style={{ marginBottom: 24 }}>
        {[
          { label: "سفارشات فعال", value: active, icon: "⚡", color: "#f59e0b" },
          { label: "تکمیل شده", value: completed, icon: "✅", color: "#22c55e" },
          { label: "ناموفق", value: failed, icon: "⚠️", color: "#ef4444" },
          { label: "خدمات", value: services.length, icon: "🎯", color: "#6366f1" },
        ].map((k, i) => (
          <motion.div key={k.label} className="card kpi" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }} whileHover={{ y: -4 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span className="label">{k.label}</span>
              <span style={{ fontSize: 22 }}>{k.icon}</span>
            </div>
            <div className="stat" style={{ color: k.color, background: "none", WebkitTextFillColor: k.color }}>
              {loading ? <div className="skeleton" style={{ width: 40, height: 28 }} /> : <AnimatedNumber value={k.value} />}
            </div>
          </motion.div>
        ))}
      </div>

      <h2>خدمات موجود</h2>
      {loading ? (
        <div className="grid">{[1,2,3,4].map(i => <div key={i} className="card"><div className="skeleton" style={{ width: "60%", marginBottom: 10 }} /><div className="skeleton" style={{ width: "90%" }} /></div>)}</div>
      ) : (
        <div className="grid">
          {services.map((s, i) => (
            <motion.div key={s.id} className="card" initial={{ opacity: 0, scale: 0.96 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: i * 0.06 }} whileHover={{ y: -4, boxShadow: "0 12px 40px rgba(99,102,241,0.25)" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "start" }}>
                <h3 style={{ margin: 0 }}>{s.name}</h3>
                <span className="badge ok">فعال</span>
              </div>
              <p style={{ color: "var(--muted)", fontSize: 13, margin: "8px 0" }}>{s.description}</p>
              <div style={{ display: "flex", gap: 12, marginTop: 10, fontSize: 13 }}>
                <span>🪙 {s.price_coins}</span>
                <span>💰 {s.price_money}</span>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}