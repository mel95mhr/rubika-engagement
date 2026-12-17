import { useState } from "react";
import { motion } from "framer-motion";
import { useAuth } from "../AuthContext";
import { useNavigate } from "react-router-dom";
import LogoMark from "../components/LogoMark";

export default function Login() {
  const { requestOtp, login } = useAuth();
  const nav = useNavigate();
  const [phone, setPhone] = useState("");
  const [code, setCode] = useState("");
  const [step, setStep] = useState(1);
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);
  const [devCode, setDevCode] = useState("");

  const send = async () => {
    setLoading(true); setErr("");
    try {
      const res = await requestOtp(phone);
      setDevCode((res && res.dev_code) || "");
      setStep(2);
    } catch (e) { setErr(e.message); }
    setLoading(false);
  };
  const verify = async () => {
    setLoading(true); setErr("");
    try {
      const u = await login(phone, code);
      nav(u.is_admin ? "/admin" : "/");
    } catch (e) { setErr(e.message); }
    setLoading(false);
  };

  return (
    <div className="center" style={{ minHeight: "100vh", flexDirection: "column", gap: 20 }}>
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} style={{ textAlign: "center" }}>
        <div style={{ margin: "0 auto 12px" }}><LogoMark size={72} letter="R" /></div>
        <h1 style={{ margin: 0 }}>عضو بگیر روبیکا</h1>
        <p style={{ color: "var(--muted)" }}>ورود / ثبت‌نام</p>
      </motion.div>
      <motion.div className="card" initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.15 }} style={{ width: 380, maxWidth: "92%" }}>
        <AnimateStep step={step}>
          {step === 1 ? (
            <>
              <label style={{ fontSize: 13, color: "var(--muted)" }}>شماره موبایل</label>
              <input className="input" placeholder="09xxxxxxxxx" value={phone} onChange={e => setPhone(e.target.value)} />
              <motion.button className="btn" style={{ width: "100%", marginTop: 10 }} whileTap={{ scale: 0.97 }} onClick={send} disabled={loading}>
                {loading ? "در حال ارسال..." : "ارسال کد"}
              </motion.button>
            </>
          ) : (
            <>
              <p style={{ color: "var(--muted)", fontSize: 13 }}>کد به شماره شما ارسال شد.</p>
              {devCode && <p style={{ fontSize: 13, color: "var(--warn, #f59e0b)" }}>کد آزمایشی (SMS تنظیم نشده): <b>{devCode}</b></p>}
              <label style={{ fontSize: 13, color: "var(--muted)" }}>کد OTP</label>
              <input className="input" placeholder="123456" value={code} onChange={e => setCode(e.target.value)} />
              <div className="row" style={{ marginTop: 10 }}>
                <motion.button className="btn" whileTap={{ scale: 0.97 }} onClick={verify} disabled={loading}>{loading ? "..." : "ورود"}</motion.button>
                <button className="btn secondary" onClick={() => setStep(1)}>بازگشت</button>
              </div>
            </>
          )}
        </AnimateStep>
        {err && <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ color: "var(--err)", marginTop: 10 }}>{err}</motion.p>}

      </motion.div>
    </div>
  );
}

function AnimateStep({ children }) {
  return <motion.div initial={{ opacity: 0, x: 10 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.2 }}>{children}</motion.div>;
}
