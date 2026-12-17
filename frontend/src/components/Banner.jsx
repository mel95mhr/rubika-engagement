import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { api } from "../api";

export default function Banner({ placement = "home" }) {
  const [items, setItems] = useState([]);
  const [idx, setIdx] = useState(0);

  useEffect(() => {
    api(`/api/banners?placement=${placement}`).then(setItems).catch(() => {});
  }, [placement]);

  useEffect(() => {
    if (items.length <= 1) return;
    const t = setInterval(() => setIdx((i) => (i + 1) % items.length), 4000);
    return () => clearInterval(t);
  }, [items.length]);

  if (!items.length) return null;
  const b = items[idx];

  return (
    <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} style={{ marginBottom: 16, borderRadius: 16, overflow: "hidden", position: "relative" }}>
      <AnimatePresence mode="wait">
        <motion.a key={b.id} href={b.link || "#"} target={b.link ? "_blank" : "_self"} rel="noreferrer" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} style={{ display: "block" }}>
          {b.image_url ? (
            <img src={b.image_url} alt={b.title} style={{ width: "100%", maxHeight: 180, objectFit: "cover", display: "block" }} />
          ) : (
            <div style={{ padding: 24, background: "linear-gradient(135deg, var(--accent), var(--accent2))", color: "#fff", fontWeight: 700, textAlign: "center" }}>{b.title}</div>
          )}
        </motion.a>
      </AnimatePresence>
      {items.length > 1 && (
        <div style={{ position: "absolute", bottom: 8, left: "50%", transform: "translateX(-50%)", display: "flex", gap: 6 }}>
          {items.map((_, i) => (
            <span key={i} onClick={() => setIdx(i)} style={{ width: 8, height: 8, borderRadius: "50%", background: i === idx ? "#fff" : "rgba(255,255,255,0.5)", cursor: "pointer" }} />
          ))}
        </div>
      )}
    </motion.div>
  );
}