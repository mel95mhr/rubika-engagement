import { motion } from "framer-motion";

export default function LogoMark({ size = 36, letter = "R", className = "" }) {
  return (
    <motion.div
      className={className}
      whileHover={{ scale: 1.06, rotate: 2 }}
      transition={{ type: "spring", stiffness: 300, damping: 18 }}
      style={{
        position: "relative",
        width: size,
        height: size,
        borderRadius: Math.round(size * 0.22),
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontWeight: 800,
        fontSize: Math.round(size * 0.5),
        color: "#1D2733",
        background: "linear-gradient(135deg, #B8CE01, #FFCB4C, #B8CE01)",
        backgroundSize: "200% 200%",
        boxShadow: "0 4px 12px rgba(29, 39, 51, 0.18)",
        overflow: "hidden",
        flexShrink: 0,
        animation: "logoShift 6s ease infinite",
      }}
    >
      <motion.span
        animate={{ y: [0, -2, 0] }}
        transition={{ duration: 2.4, repeat: Infinity, ease: "easeInOut" }}
        style={{ position: "relative", zIndex: 1 }}
      >
        {letter}
      </motion.span>
      <style>{`@keyframes logoShift { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }`}</style>
    </motion.div>
  );
}