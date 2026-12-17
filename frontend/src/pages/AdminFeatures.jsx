import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../api";

export default function AdminFeatures() {
  const [flags, setFlags] = useState([]);
  const load = () => api("/api/admin/feature-flags").then(setFlags).catch(() => {});
  useEffect(() => { load(); }, []);
  const toggle = async (f) => {
    await api(`/api/admin/feature-flags/${f.key}`, { method: "PUT", body: JSON.stringify({ is_active: !f.is_active }) });
    load();
  };
  return (
    <div>
      <motion.h1 initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>بخش‌ها و قابلیت‌ها</motion.h1>
      <motion.div className="card" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
        <table>
          <thead><tr><th>کلید</th><th>نام</th><th>وضعیت</th><th></th></tr></thead>
          <tbody>
            {flags.map((f, i) => (
              <motion.tr key={f.key} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.03 }}>
                <td>{f.key}</td>
                <td>{f.label}</td>
                <td><span className={`badge ${f.is_active ? "ok" : "err"}`}>{f.is_active ? "فعال" : "غیرفعال"}</span></td>
                <td><button className="btn secondary" style={{ fontSize: 11, padding: "3px 8px" }} onClick={() => toggle(f)}>{f.is_active ? "غیرفعال" : "فعال"}</button></td>
              </motion.tr>
            ))}
          </tbody>
        </table>
      </motion.div>
    </div>
  );
}