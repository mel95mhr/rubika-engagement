import { Outlet, Link, useNavigate, useLocation } from "react-router-dom";
import { motion } from "framer-motion";
import { useAuth } from "../AuthContext";
import { useTheme } from "../ThemeContext";
import LogoMark from "../components/LogoMark";
import MotionBackground from "../components/MotionBackground";

const navItems = [
  { to: "/admin", label: "داشبورد", icon: "📊", perm: "dashboard" },
  { to: "/admin/users", label: "کاربران", icon: "👤", perm: "users" },
  { to: "/admin/orders", label: "سفارشات", icon: "📦", perm: "orders" },
  { to: "/admin/bots", label: "اکانت‌های بات", icon: "🤖", perm: "bots" },
  { to: "/admin/services", label: "خدمات", icon: "⚡", perm: "services" },
  { to: "/admin/advertise", label: "تبلیغات", icon: "📣", perm: "services" },
  { to: "/admin/pool", label: "استخر کسب سکه", icon: "🪙", perm: "pool" },
  { to: "/admin/reports", label: "گزارشات مالی", icon: "📈", perm: "reports" },
  { to: "/admin/referrals", label: "دعوت‌ها", icon: "🎁", perm: "referrals" },
  { to: "/admin/settings", label: "تنظیمات", icon: "⚙️", perm: "bots" },
  { to: "/admin/features", label: "بخش‌ها", icon: "🧩", perm: "bots" },
  { to: "/admin/command", label: "کنسول دستور", icon: "⌨️", perm: "bots" },
  { to: "/admin/discounts", label: "تخفیف‌ها", icon: "🏷️", perm: "services" },
  { to: "/admin/notifications", label: "اعلان‌ها", icon: "🔔", perm: "users" },
  { to: "/admin/permissions", label: "دسترسی‌ها", icon: "🔐", perm: "permissions" },
];

export default function AdminLayout() {
  const { user, logout } = useAuth();
  const { theme, toggle } = useTheme();
  const nav = useNavigate();
  const loc = useLocation();
  const perms = user?.is_admin ? navItems.map((n) => n.perm) : (user?.permissions || []);
  const visibleNav = navItems.filter((n) => perms.includes(n.perm));
  return (
    <div className="layout" style={{ position: "relative", minHeight: "100vh" }}>
      <MotionBackground />
      <div className="sidebar" style={{ position: "relative", zIndex: 2 }}>
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 24 }}>
          <LogoMark size={36} letter="A" />
          <h2 style={{ margin: 0, fontSize: 18 }}>پنل ادمین</h2>
        </motion.div>
        <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          {visibleNav.map(n => {
            const active = loc.pathname === n.to;
            return (
              <Link key={n.to} to={n.to} style={{ display: "flex", alignItems: "center", gap: 10, padding: "10px 12px", borderRadius: 10, color: active ? "#fff" : "var(--muted)", background: active ? "linear-gradient(135deg,rgba(99,102,241,0.25),rgba(139,92,246,0.15))" : "transparent", fontWeight: active ? 600 : 400, transition: "all .15s" }}>
                <span>{n.icon}</span><span>{n.label}</span>
              </Link>
            );
          })}
          <Link to="/" style={{ display: "flex", alignItems: "center", gap: 10, padding: "10px 12px", borderRadius: 10, color: "var(--muted)", marginTop: 8 }}>👁️ مشاهده اپ</Link>
          <button className="btn secondary" style={{ marginTop: 12 }} onClick={() => { logout(); nav("/login"); }}>خروج</button>
        </div>
      </div>
      <div className="main" style={{ position: "relative", zIndex: 1 }}>
        <div className="topbar" style={{ marginBottom: 16, borderRadius: 12, position: "relative", zIndex: 2 }}>
          <strong>پنل مدیریت</strong>
          <span style={{ color: "var(--muted)", fontSize: 13 }}>{user?.phone}</span>
          <button className="btn secondary" style={{ fontSize: 12, padding: "4px 10px" }} onClick={toggle}>{theme === "dark" ? "🌙" : "☀️"}</button>
        </div>
        <Outlet />
      </div>
    </div>
  );
}