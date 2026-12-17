import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../api";

export default function AdminBanners() {
  const [items, setItems] = useState([]);
  const [form, setForm] = useState({ title: "", image_url: "", link: "", placement: "home", is_active: true, sort_order: 0 });
  const load = () => api("/api/admin/banners").then(setItems).catch(() => {});
  useEffect(() => { load(); }, []);

  const onFile = (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    const r = new FileReader();
    r.onload = () => setForm((x) => ({ ...x, image_url: r.result }));
    r.readAsDataURL(f);
  };

  const create = async () => {
    await api("/api/admin/banners", { method: "POST", body: JSON.stringify(form) });
    setForm({ title: "", image_url: "", link: "", placement: "home", is_active: true, sort_order: 0 });
    load();
  };

  const toggle = async (b) => {
    await api(`/api/admin/banners/${b.id}`, { method: "PUT", body: JSON.stringify({ is_active: !b.is_active }) });
    load();
  };

  const remove = async (b) => {
    if (!window.confirm("حذف بنر؟")) return;
    await api(`/api/admin/banners/${b.id}`, { method: "DELETE" });
    load();
  };

  return (
    <div>
      <motion.h1 initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>بنرهای تبلیغاتی</motion.h1>
      <motion.div className="card" initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ marginBottom: 16 }}>
        <input className="input" placeholder="عنوان" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
        <input className="input" placeholder="لینک (اختیاری)" value={form.link} onChange={(e) => setForm({ ...form, link: e.target.value })} />
        <input className="input" placeholder="آدرس تصویر (یا آپلود کنید)" value={form.image_url.startsWith("data:") ? "" : form.image_url} onChange={(e) => setForm({ ...form, image_url: e.target.value })} />
        <input type="file" accept="image/*" onChange={onFile} style={{ margin: "8px 0" }} />
        {form.image_url && <img src={form.image_url} alt="" style={{ maxWidth: 240, maxHeight: 120, objectFit: "cover", borderRadius: 8, marginBottom: 8 }} />}
        <div className="row" style={{ gap: 8 }}>
          <select className="input" style={{ width: 160 }} value={form.placement} onChange={(e) => setForm({ ...form, placement: e.target.value })}>
            <option value="home">خانه</option>
            <option value="services">خدمات</option>
            <option value="shop">فروشگاه</option>
          </select>
          <input className="input" type="number" placeholder="ترتیب" style={{ width: 100 }} value={form.sort_order} onChange={(e) => setForm({ ...form, sort_order: +e.target.value })} />
          <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <input type="checkbox" checked={form.is_active} onChange={(e) => setForm({ ...form, is_active: e.target.checked })} /> فعال
          </label>
          <button className="btn" onClick={create} disabled={!form.image_url && !form.title}>افزودن بنر</button>
        </div>
      </motion.div>

      <div className="grid">
        {items.map((b, i) => (
          <motion.div key={b.id} className="card" initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.05 }}>
            {b.image_url && <img src={b.image_url} alt={b.title} style={{ width: "100%", maxHeight: 120, objectFit: "cover", borderRadius: 8, marginBottom: 8 }} />}
            <h3 style={{ margin: "4px 0" }}>{b.title || "—"}</h3>
            <p style={{ color: "var(--muted)", fontSize: 12 }}>{b.placement} · {b.is_active ? "فعال" : "غیرفعال"}</p>
            <div className="row" style={{ gap: 6, marginTop: 8 }}>
              <button className="btn secondary" style={{ fontSize: 11, padding: "3px 8px" }} onClick={() => toggle(b)}>{b.is_active ? "غیرفعال" : "فعال"}</button>
              <button className="btn danger" style={{ fontSize: 11, padding: "3px 8px" }} onClick={() => remove(b)}>حذف</button>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}