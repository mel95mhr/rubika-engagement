import { useState } from "react";
import { motion } from "framer-motion";
import { useAuth } from "../AuthContext";
import { useNavigate } from "react-router-dom";
import LogoMark from "../components/LogoMark";

export default function AdminLogin() {
  const { adminLogin } = useAuth();
  const nav = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async () => {
    setLoading(true); setErr("");
    try {
      const u = await adminLogin(username, password);
      nav(u.is_admin ? "/admin" : "/");
    } catch (e) { setErr(e.message); }
    setLoading(false);
  };

  return (
    <div className="center" style={{ minHeight: "100vh", flexDirection: "column", gap: 20 }}>
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} style={{ textAlign: "center" }}>
        <div style={{ margin: "0 auto 12px" }}><LogoMark size={72} letter="A" /></div>
        <h1 style={{ margin: 0 }}>پنل مدیریت</h1>
        <p style={{ color: "var(--muted)" }}>ورود مدیر</p>
      </motion.div>
      <motion.div className="card" initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.15 }} style={{ width: 380, maxWidth: "92%" }}>
        <label style={{ fontSize: 13, color: "var(--muted)" }}>نام کاربری</label>
        <input className="input" placeholder="نام کاربری" value={username} onChange={e => setUsername(e.target.value)} />
        <label style={{ fontSize: 13, color: "var(--muted)", marginTop: 10, display: "block" }}>رمز عبور</label>
        <input className="input" type="password" placeholder="رمز عبور" value={password} onChange={e => setPassword(e.target.value)} onKeyDown={e => { if (e.key === "Enter") submit(); }} />
        <motion.button className="btn" style={{ width: "100%", marginTop: 10 }} whileTap={{ scale: 0.97 }} onClick={submit} disabled={loading}>
          {loading ? "در حال ورود..." : "ورود"}
        </motion.button>
        {err && <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ color: "var(--err)", marginTop: 10 }}>{err}</motion.p>}
      </motion.div>
    </div>
  );
}
