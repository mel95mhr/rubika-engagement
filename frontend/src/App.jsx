import { Routes, Route, Navigate, useLocation } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { useAuth } from "./AuthContext";
import Login from "./pages/Login";
import AdminLogin from "./pages/AdminLogin";
import ClientLayout from "./pages/ClientLayout";
import Home from "./pages/Home";
import Services from "./pages/Services";
import Shop from "./pages/Shop";
import Advertise from "./pages/Advertise";
import Earn from "./pages/Earn";
import Orders from "./pages/Orders";
import Wallet from "./pages/Wallet";
import Transactions from "./pages/Transactions";
import AdminLayout from "./pages/AdminLayout";
import AdminDashboard from "./pages/AdminDashboard";
import AdminUsers from "./pages/AdminUsers";
import AdminOrders from "./pages/AdminOrders";
import AdminBots from "./pages/AdminBots";
import AdminServices from "./pages/AdminServices";
import AdminPool from "./pages/AdminPool";
import AdminAdvertise from "./pages/AdminAdvertise";
import AdminReports from "./pages/AdminReports";
import AdminReferrals from "./pages/AdminReferrals";
import AdminSettings from "./pages/AdminSettings";
import AdminFeatures from "./pages/AdminFeatures";
import AdminCommand from "./pages/AdminCommand";
import AdminDiscounts from "./pages/AdminDiscounts";
import AdminNotifications from "./pages/AdminNotifications";
import AdminPermissions from "./pages/AdminPermissions";
import Invite from "./pages/Invite";
import Notifications from "./pages/Notifications";

const pageVariants = {
  initial: { opacity: 0, y: 12 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.25, ease: "easeOut" } },
  exit: { opacity: 0, y: -8, transition: { duration: 0.15 } },
};

function Protected({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="center">در حال بارگذاری...</div>;
  if (!user) return <Navigate to="/login" replace />;
  return children;
}
function AdminRoute({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="center">در حال بارگذاری...</div>;
  if (!user) return <Navigate to="/admin/login" replace />;
  if (!user.is_admin) return <Navigate to="/" replace />;
  return children;
}

export default function App() {
  const location = useLocation();
  return (
    <AnimatePresence mode="wait">
      <motion.div key={location.pathname} variants={pageVariants} initial="initial" animate="animate" exit="exit">
        <Routes location={location}>
          <Route path="/login" element={<Login />} />
          <Route path="/admin/login" element={<AdminLogin />} />
          <Route path="/shop" element={<Shop />} />
          <Route path="/" element={<Protected><ClientLayout /></Protected>}>
            <Route index element={<Home />} />
            <Route path="services" element={<Services />} />
            <Route path="advertise" element={<Advertise />} />
            <Route path="earn" element={<Earn />} />
            <Route path="orders" element={<Orders />} />
            <Route path="wallet" element={<Wallet />} />
            <Route path="transactions" element={<Transactions />} />
            <Route path="invite" element={<Invite />} />
            <Route path="notifications" element={<Notifications />} />
          </Route>
          <Route path="/admin" element={<AdminRoute><AdminLayout /></AdminRoute>}>
            <Route index element={<AdminDashboard />} />
            <Route path="users" element={<AdminUsers />} />
            <Route path="orders" element={<AdminOrders />} />
            <Route path="bots" element={<AdminBots />} />
            <Route path="services" element={<AdminServices />} />
            <Route path="pool" element={<AdminPool />} />
            <Route path="advertise" element={<AdminAdvertise />} />
            <Route path="reports" element={<AdminReports />} />
            <Route path="referrals" element={<AdminReferrals />} />
            <Route path="settings" element={<AdminSettings />} />
            <Route path="features" element={<AdminFeatures />} />
            <Route path="command" element={<AdminCommand />} />
            <Route path="discounts" element={<AdminDiscounts />} />
            <Route path="notifications" element={<AdminNotifications />} />
            <Route path="permissions" element={<AdminPermissions />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </motion.div>
    </AnimatePresence>
  );
}