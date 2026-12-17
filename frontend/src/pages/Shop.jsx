import { useFeatureFlags } from "../FeatureFlagsContext";
import Services from "./Services";

export default function Shop() {
  const { isEnabled } = useFeatureFlags();
  if (!isEnabled("shop")) return <div className="center">فروشگاه در حال حاضر غیرفعال است.</div>;
  return <Services title="فروشگاه" />;
}