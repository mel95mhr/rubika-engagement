import { useState } from "react";
import { motion } from "framer-motion";
import { api } from "../api";

export default function AdminCommand() {
  const [cmd, setCmd] = useState("");
  const [log, setLog] = useState([]);
  const [loading, setLoading] = useState(false);

  const run = async () => {
    if (!cmd.trim()) return;
    setLoading(true);
    try {
      const r = await api("/api/admin/command", { method: "POST", body: JSON.stringify({ command: cmd }) });
      setLog((l) => [{ ok: true, text: cmd, msg: r.message, result: r.result }, ...l]);
    } catch (e) {
      setLog((l) => [{ ok: false, text: cmd, msg: e.message }, ...l]);
    }
    setCmd("");
    setLoading(false);
  };

  return (
    <div>
      <motion.h1 initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>کنسول دستورات</motion.h1>
      <motion.div className="card" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
        <p style={{ color: "var(--muted)", fontSize: 13 }}>دستور را بنویسید؛ به صورت خودکار اعمال می‌شود. مثال‌ها: «فعال shop», «غیرفعال خدمت 2», «تنظیم delay_min 1.5», «فعال همه», «وضعیت»</p>
        <div className="row" style={{ gap: 8, marginTop: 8 }}>
          <input className="input" placeholder="دستور..." value={cmd} onChange={(e) => setCmd(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter") run(); }} />
          <button className="btn" onClick={run} disabled={loading || !cmd.trim()}>{loading ? "..." : "اجرا"}</button>
        </div>
      </motion.div>
      <div style={{ marginTop: 12 }}>
        {log.map((l, i) => (
          <motion.div key={i} className="card" initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ borderLeft: `4px solid ${l.ok ? "var(--ok)" : "var(--err)"}` }}>
            <div style={{ fontWeight: 600, fontSize: 13 }}>{l.text}</div>
            <div style={{ color: l.ok ? "var(--ok)" : "var(--err)", fontSize: 13, marginTop: 4 }}>{l.msg}</div>
            {l.result && <pre style={{ fontSize: 11, color: "var(--muted)", marginTop: 6, whiteSpace: "pre-wrap" }}>{JSON.stringify(l.result, null, 1)}</pre>}
          </motion.div>
        ))}
      </div>
    </div>
  );
}