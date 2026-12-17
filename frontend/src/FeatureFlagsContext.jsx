import { createContext, useContext, useEffect, useState, useCallback } from "react";
import { api } from "./api";

const Ctx = createContext(null);
export function FeatureFlagsProvider({ children }) {
  const [flags, setFlags] = useState({});
  const [loaded, setLoaded] = useState(false);
  const load = useCallback(() => {
    api("/api/feature-flags").then((list) => {
      const m = {};
      (list || []).forEach((f) => { m[f.key] = f.is_active; });
      setFlags(m);
      setLoaded(true);
    }).catch(() => setLoaded(true));
  }, []);
  useEffect(() => { load(); }, [load]);
  const isEnabled = (key) => (key in flags ? flags[key] : true);
  return <Ctx.Provider value={{ flags, loaded, isEnabled, reload: load }}>{children}</Ctx.Provider>;
}
export const useFeatureFlags = () => useContext(Ctx);