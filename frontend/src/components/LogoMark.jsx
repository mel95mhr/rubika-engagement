export default function LogoMark({ size = 36, letter = "R", className = "" }) {
  return (
    <div
      className={className}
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
        background: "linear-gradient(135deg, #B8CE01, #FFCB4C)",
        boxShadow: "0 4px 12px rgba(29, 39, 51, 0.18)",
        overflow: "hidden",
        flexShrink: 0,
      }}
    >
      <span style={{ position: "relative", zIndex: 1 }}>{letter}</span>
    </div>
  );
}
