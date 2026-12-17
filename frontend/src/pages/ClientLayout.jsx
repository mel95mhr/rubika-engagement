import { Outlet, Link, useNavigate, useLocation } from "react-router-dom";
import { motion } from "framer-motion";
import { useAuth } from "../AuthContext";
import { useTheme } from "../ThemeContext";
import { useFeatureFlags } from "../FeatureFlagsContext";
import LogoMark from "../components/LogoMark";
import MotionBackground from "../components/MotionBackground";

const navItems = [
  { to: "/", label: "خانه", icon: "🏠" },
  { to: "/services", label: "خدمات", icon: "⚡", flag: "services" },
  { to: "/shop", label: "فروشگاه", icon: "🛒", flag: "shop" },
  { to: "/advertise", label: "تبلیغ", icon: "📣", flag: "advertise" },
  { to: "/earn", label: "کسب سکه", icon: "🪙", flag: "earn" },
  { to: "/orders", label: "سفارشات", icon: "📦", flag: "orders" },
  { to: "/wallet", label: "کیف پول", icon: "💳", flag: "wallet" },
  { to: "/invite", label: "دعوت", icon: "🎁", flag: "referrals" },
  { to: "/notifications", label: "اعلان‌ها", icon: "🔔", flag: "notifications" },
];

export default function ClientLayout() {
  const { user, logout } = useAuth();
  const { theme, toggle } = useTheme();
  const { isEnabled } = useFeatureFlags();
  const nav = useNavigate();
  const loc = useLocation();
  return (
    <div style={{ position: "relative", minHeight: "100vh" }}>
      <MotionBackground />
      <div className="topbar" style={{ position: "relative", zIndex: 2 }}>
        <motion.div initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <LogoMark size={34} letter="R" />
          <strong>عضو بگیر روبیکا</strong>
        </motion.div>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <motion.span key={user?.coins} initial={{ scale: 1.3 }} animate={{ scale: 1 }} style={{ background: "rgba(99,102,241,0.15)", padding: "6px 12px", borderRadius: 999, fontSize: 13, fontWeight: 600 }}>
            🪙 {user?.coins}
          </motion.span>
          <button className="btn secondary" onClick={toggle} title="روز/شب">{theme === "dark" ? "🌙" : "☀️"}</button>
          <button className="btn secondary" onClick={() => { logout(); nav("/login"); }}>خروج</button>
        </div>
      </div>
      <div className="container" style={{ paddingBottom: 80, position: "relative", zIndex: 1 }}>
        <Outlet />
      </div>
      <nav className="bottom">
        {navItems.filter((n) => !n.flag || isEnabled(n.flag)).map(n => {
          const active = loc.pathname === n.to;
          return (
            <Link key={n.to} to={n.to} className={active ? "active" : ""}>
              <span style={{ fontSize: 18 }}>{n.icon}</span>
              <span>{n.label}</span>
              {active && <motion.div layoutId="nav-indicator" style={{ position: "absolute", bottom: 0, height: 2, width: 24, background: "var(--accent)", borderRadius: 2 }} />}
            </Link>
          );
        })}
      </nav>
    </div>
  );
}