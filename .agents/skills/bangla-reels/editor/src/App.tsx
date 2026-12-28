import React, { useMemo, useRef, useState } from "react";

interface ThemeTokens {
  name: string;
  font: string;
  accent: string;
  secondaryAccent: string;
  text: string;
  panel: string;
  opacity: number;
  radius: number;
  captionSize: number;
  captionX: number;
  captionY: number;
  cardX: number;
  cardY: number;
  cardWidth: number;
  cardTitleSize: number;
  cardTagSize: number;
  slideMs: number;
  highlight: boolean;
  cards: boolean;
  musicDb: number;
  sfxDb: number;
  hdrNpl: number;
  hdrPeak: number;
  saturation: number;
  gamma: number;
  contrast: number;
  crf: number;
  safeZone: "reels" | "shorts" | "tiktok" | "clean";
}

const PRESET_THEMES: Record<string, ThemeTokens> = {
  mint: { name: "Mint", font: "Hind Siliguri", accent: "#53FFB7", secondaryAccent: "#38BDF8", text: "#FFFFFF", panel: "#091019", opacity: 0.87, radius: 20, captionSize: 89, captionX: 508, captionY: 1340, cardX: 70, cardY: 164, cardWidth: 810, cardTitleSize: 64, cardTagSize: 33, slideMs: 150, highlight: true, cards: true, musicDb: -25, sfxDb: -19, hdrNpl: 410, hdrPeak: 4.5, saturation: 1.02, gamma: 1.03, contrast: 1.0, crf: 16, safeZone: "reels" },
  "zhs-signature": { name: "ZHS Signature", font: "Hind Siliguri", accent: "#2DD4BF", secondaryAccent: "#F59E0B", text: "#FFFFFF", panel: "#0B1120", opacity: 0.89, radius: 22, captionSize: 88, captionX: 508, captionY: 1340, cardX: 70, cardY: 164, cardWidth: 820, cardTitleSize: 62, cardTagSize: 32, slideMs: 165, highlight: true, cards: true, musicDb: -25, sfxDb: -19, hdrNpl: 410, hdrPeak: 4.5, saturation: 1.03, gamma: 1.02, contrast: 1.02, crf: 16, safeZone: "reels" },
  sunset: { name: "Sunset", font: "Hind Siliguri", accent: "#FFBB66", secondaryAccent: "#FB7185", text: "#FFFFFF", panel: "#1B1028", opacity: 0.87, radius: 20, captionSize: 84, captionX: 508, captionY: 1340, cardX: 70, cardY: 164, cardWidth: 810, cardTitleSize: 64, cardTagSize: 33, slideMs: 225, highlight: true, cards: true, musicDb: -25, sfxDb: -19, hdrNpl: 410, hdrPeak: 4.5, saturation: 1.02, gamma: 1.03, contrast: 1.0, crf: 16, safeZone: "reels" },
  midnight: { name: "Midnight", font: "Hind Siliguri", accent: "#38BDF8", secondaryAccent: "#818CF8", text: "#F8FAFC", panel: "#020617", opacity: 0.9, radius: 20, captionSize: 88, captionX: 508, captionY: 1340, cardX: 70, cardY: 164, cardWidth: 810, cardTitleSize: 62, cardTagSize: 32, slideMs: 155, highlight: true, cards: true, musicDb: -26, sfxDb: -20, hdrNpl: 420, hdrPeak: 4.6, saturation: 1.0, gamma: 1.02, contrast: 1.03, crf: 16, safeZone: "reels" },
  "apple-minimal": { name: "Apple Minimal", font: "Hind Siliguri", accent: "#0A84FF", secondaryAccent: "#30D158", text: "#FFFFFF", panel: "#111113", opacity: 0.78, radius: 26, captionSize: 82, captionX: 540, captionY: 1350, cardX: 74, cardY: 170, cardWidth: 800, cardTitleSize: 58, cardTagSize: 30, slideMs: 180, highlight: true, cards: true, musicDb: -27, sfxDb: -22, hdrNpl: 400, hdrPeak: 4.4, saturation: 1.0, gamma: 1.02, contrast: 1.0, crf: 16, safeZone: "reels" },
  "cyber-purple": { name: "Cyber Purple", font: "Hind Siliguri", accent: "#C084FC", secondaryAccent: "#22D3EE", text: "#FAF5FF", panel: "#140924", opacity: 0.88, radius: 18, captionSize: 88, captionX: 508, captionY: 1340, cardX: 70, cardY: 164, cardWidth: 810, cardTitleSize: 64, cardTagSize: 33, slideMs: 140, highlight: true, cards: true, musicDb: -24, sfxDb: -18, hdrNpl: 410, hdrPeak: 4.5, saturation: 1.05, gamma: 1.03, contrast: 1.04, crf: 16, safeZone: "reels" },
  "glass-pro": { name: "Glass Pro", font: "Hind Siliguri", accent: "#67E8F9", secondaryAccent: "#A7F3D0", text: "#FFFFFF", panel: "#0F172A", opacity: 0.72, radius: 24, captionSize: 84, captionX: 540, captionY: 1345, cardX: 70, cardY: 168, cardWidth: 810, cardTitleSize: 60, cardTagSize: 32, slideMs: 190, highlight: true, cards: true, musicDb: -25, sfxDb: -20, hdrNpl: 410, hdrPeak: 4.5, saturation: 1.01, gamma: 1.02, contrast: 1.01, crf: 16, safeZone: "reels" },
  editorial: { name: "Editorial", font: "Hind Siliguri", accent: "#E06348", secondaryAccent: "#FBBF24", text: "#FAF9F5", panel: "#1C1917", opacity: 0.9, radius: 14, captionSize: 82, captionX: 540, captionY: 1360, cardX: 70, cardY: 172, cardWidth: 800, cardTitleSize: 58, cardTagSize: 30, slideMs: 210, highlight: true, cards: true, musicDb: -26, sfxDb: -21, hdrNpl: 400, hdrPeak: 4.3, saturation: 0.98, gamma: 1.01, contrast: 1.02, crf: 16, safeZone: "reels" },
  cinematic: { name: "Cinematic", font: "Hind Siliguri", accent: "#FBBF24", secondaryAccent: "#F97316", text: "#FFFBEB", panel: "#0C0A09", opacity: 0.86, radius: 16, captionSize: 80, captionX: 540, captionY: 1370, cardX: 72, cardY: 176, cardWidth: 800, cardTitleSize: 58, cardTagSize: 30, slideMs: 230, highlight: true, cards: true, musicDb: -24, sfxDb: -20, hdrNpl: 430, hdrPeak: 4.8, saturation: 1.04, gamma: 1.02, contrast: 1.05, crf: 16, safeZone: "reels" },
  "creator-pop": { name: "Creator Pop", font: "Hind Siliguri", accent: "#FACC15", secondaryAccent: "#4ADE80", text: "#FFFFFF", panel: "#111827", opacity: 0.91, radius: 24, captionSize: 92, captionX: 508, captionY: 1330, cardX: 66, cardY: 160, cardWidth: 820, cardTitleSize: 66, cardTagSize: 34, slideMs: 130, highlight: true, cards: true, musicDb: -23, sfxDb: -17, hdrNpl: 410, hdrPeak: 4.5, saturation: 1.06, gamma: 1.03, contrast: 1.03, crf: 16, safeZone: "reels" },
};

const GRAPHIC_COMPONENTS = [
  "HookTitle", "FeatureCard", "StatCounter", "ComparisonCard", "StepIndicator",
  "TechLogoReveal", "PriceTag", "CodeBlock", "ScreenHighlight", "AnimatedArrow",
  "ProgressBar", "BeforeAfter", "WarningCard", "SocialCTA", "EndCard",
];

const SAMPLE_WORDS = ["বাংলা", "টেক", "রিল", "স্টুডিও"];

export default function App() {
  const [history, setHistory] = useState<ThemeTokens[]>([PRESET_THEMES.mint]);
  const [histIdx, setHistIdx] = useState(0);
  const [activeComponent, setActiveComponent] = useState("FeatureCard");
  const [timeSec, setTimeSec] = useState(1.2);
  const [beforeAfter, setBeforeAfter] = useState(false);
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [customThemeName, setCustomThemeName] = useState("My Theme v02");
  const stageRef = useRef<HTMLDivElement | null>(null);
  const dragging = useRef(false);

  const theme = history[histIdx];
  const activeWordIdx = useMemo(() => Math.floor(timeSec * 1.4) % SAMPLE_WORDS.length, [timeSec]);

  const updateTheme = (patch: Partial<ThemeTokens>) => {
    const next = { ...theme, ...patch };
    const sliced = history.slice(0, histIdx + 1);
    setHistory([...sliced, next]);
    setHistIdx(sliced.length);
  };

  const undo = () => setHistIdx((i) => Math.max(0, i - 1));
  const redo = () => setHistIdx((i) => Math.min(history.length - 1, i + 1));

  const downloadJson = (filename: string, data: unknown) => {
    const blob = new Blob([JSON.stringify(data, null, 2) + "\n"], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  const onStagePointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (!dragging.current || !stageRef.current) return;
    const rect = stageRef.current.getBoundingClientRect();
    const x = Math.round(((e.clientX - rect.left) / rect.width) * 1080);
    const y = Math.round(((e.clientY - rect.top) / rect.height) * 1920);
    updateTheme({
      captionX: Math.max(120, Math.min(960, x)),
      captionY: Math.max(140, Math.min(1800, y)),
    });
  };

  return (
    <div style={{ display: "grid", gridTemplateColumns: "320px 1fr 340px", minHeight: "100vh", background: "#070b12", color: "#e2e8f0" }}>
      {/* Left Sidebar: Themes & Components */}
      <aside style={{ padding: 16, borderRight: "1px solid #1e293b", overflowY: "auto" }}>
        <h2 style={{ margin: "0 0 4px", fontSize: 18 }}>ZHS Reel Studio</h2>
        <div style={{ fontSize: 12, color: "#94a3b8", marginBottom: 14 }}>Live Visual Design Editor v2.0</div>

        <label style={{ fontSize: 12, color: "#94a3b8" }}>Load Local Video Preview</label>
        <input
          type="file"
          accept="video/*"
          style={{ width: "100%", margin: "6px 0 14px", fontSize: 12 }}
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) setVideoUrl(URL.createObjectURL(file));
          }}
        />

        <div style={{ fontSize: 12, fontWeight: 700, marginBottom: 8 }}>Themes ({Object.keys(PRESET_THEMES).length})</div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6, marginBottom: 16 }}>
          {Object.entries(PRESET_THEMES).map(([id, t]) => (
            <button
              key={id}
              onClick={() => updateTheme(t)}
              style={{
                padding: "8px 10px",
                borderRadius: 8,
                border: theme.name === t.name ? `1px solid ${t.accent}` : "1px solid #1e293b",
                background: "#0f172a",
                color: "#f8fafc",
                fontSize: 12,
                textAlign: "left",
                cursor: "pointer",
              }}
            >
              <span style={{ display: "inline-block", width: 8, height: 8, borderRadius: 99, background: t.accent, marginRight: 6 }} />
              {t.name}
            </button>
          ))}
        </div>

        <div style={{ fontSize: 12, fontWeight: 700, marginBottom: 8 }}>Motion Graphics (15)</div>
        <select
          value={activeComponent}
          onChange={(e) => setActiveComponent(e.target.value)}
          style={{ width: "100%", padding: 8, borderRadius: 8, background: "#0f172a", color: "#fff", border: "1px solid #334155" }}
        >
          {GRAPHIC_COMPONENTS.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>

        <div style={{ display: "flex", gap: 8, marginTop: 14 }}>
          <button onClick={undo} disabled={histIdx === 0} style={{ flex: 1, padding: 8, borderRadius: 8, background: "#1e293b", color: "#fff", border: "none", cursor: "pointer" }}>Undo</button>
          <button onClick={redo} disabled={histIdx >= history.length - 1} style={{ flex: 1, padding: 8, borderRadius: 8, background: "#1e293b", color: "#fff", border: "none", cursor: "pointer" }}>Redo</button>
        </div>
        <button
          onClick={() => setBeforeAfter((v) => !v)}
          style={{ width: "100%", marginTop: 8, padding: 8, borderRadius: 8, background: beforeAfter ? theme.accent : "#0f172a", color: beforeAfter ? "#020617" : "#fff", border: "1px solid #334155", cursor: "pointer", fontWeight: 600 }}
        >
          {beforeAfter ? "Showing: Original (Before)" : "Compare Before / After"}
        </button>
      </aside>

      {/* Center Stage: 9:16 Vertical Preview */}
      <main style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: 20, gap: 14 }}>
        <div
          ref={stageRef}
          onPointerMove={onStagePointerMove}
          onPointerUp={() => { dragging.current = false; }}
          onPointerLeave={() => { dragging.current = false; }}
          style={{
            position: "relative",
            width: 324,
            height: 576,
            borderRadius: 18,
            overflow: "hidden",
            border: "2px solid #334155",
            background: "linear-gradient(160deg,#0f172a,#1e293b)",
            userSelect: "none",
          }}
        >
          {videoUrl && (
            <video
              src={videoUrl}
              muted
              playsInline
              style={{
                width: "100%",
                height: "100%",
                objectFit: "cover",
                filter: beforeAfter ? "none" : `saturate(${theme.saturation}) contrast(${theme.contrast}) brightness(${theme.gamma})`,
              }}
            />
          )}

          {!beforeAfter && theme.cards && (
            <div
              style={{
                position: "absolute",
                left: `${(theme.cardX / 1080) * 100}%`,
                top: `${(theme.cardY / 1920) * 100}%`,
                width: `${(theme.cardWidth / 1080) * 100}%`,
                background: theme.panel,
                opacity: theme.opacity,
                borderRadius: Math.max(6, theme.radius * 0.45),
                padding: "10px 12px",
                borderLeft: `4px solid ${theme.accent}`,
              }}
            >
              <div style={{ fontSize: 10, color: theme.accent, fontWeight: 700, letterSpacing: 0.6 }}>{activeComponent.toUpperCase()}</div>
              <div style={{ fontSize: 15, color: theme.text, fontWeight: 700, marginTop: 2 }}>ZHS Reel Studio</div>
            </div>
          )}

          {!beforeAfter && (
            <div
              onPointerDown={() => { dragging.current = true; }}
              title="Drag to reposition caption"
              style={{
                position: "absolute",
                left: `${(theme.captionX / 1080) * 100}%`,
                top: `${(theme.captionY / 1920) * 100}%`,
                transform: "translate(-50%, -50%)",
                background: theme.panel,
                opacity: theme.opacity,
                borderRadius: Math.max(6, theme.radius * 0.5),
                padding: "8px 14px",
                cursor: "grab",
                whiteSpace: "nowrap",
                fontSize: Math.max(12, theme.captionSize * 0.24),
                fontWeight: 700,
              }}
            >
              {SAMPLE_WORDS.map((w, idx) => (
                <span key={idx} style={{ color: theme.highlight && idx === activeWordIdx ? theme.accent : theme.text, marginRight: idx < SAMPLE_WORDS.length - 1 ? 6 : 0 }}>
                  {w}
                </span>
              ))}
            </div>
          )}
        </div>

        <div style={{ width: 324 }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12, color: "#94a3b8" }}>
            <span>Timeline Preview (drag caption above)</span>
            <span>{timeSec.toFixed(1)}s / 5.0s</span>
          </div>
          <input type="range" min={0} max={5} step={0.1} value={timeSec} onChange={(e) => setTimeSec(parseFloat(e.target.value))} style={{ width: "100%" }} />
        </div>
      </main>

      {/* Right Inspector: Colors, Typography, Audio, Export */}
      <aside style={{ padding: 16, borderLeft: "1px solid #1e293b", overflowY: "auto", display: "flex", flexDirection: "column", gap: 10 }}>
        <div style={{ fontSize: 13, fontWeight: 700 }}>Style & Typography</div>
        <label style={{ fontSize: 12 }}>Font
          <input value={theme.font} onChange={(e) => updateTheme({ font: e.target.value })} style={{ width: "100%", padding: 6, marginTop: 4, background: "#0f172a", color: "#fff", border: "1px solid #334155", borderRadius: 6 }} />
        </label>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
          <label style={{ fontSize: 12 }}>Accent <input type="color" value={theme.accent} onChange={(e) => updateTheme({ accent: e.target.value })} style={{ width: "100%", height: 32 }} /></label>
          <label style={{ fontSize: 12 }}>Panel <input type="color" value={theme.panel} onChange={(e) => updateTheme({ panel: e.target.value })} style={{ width: "100%", height: 32 }} /></label>
        </div>
        <label style={{ fontSize: 12 }}>Caption Size ({theme.captionSize}px)
          <input type="range" min={48} max={120} value={theme.captionSize} onChange={(e) => updateTheme({ captionSize: Number(e.target.value) })} style={{ width: "100%" }} />
        </label>
        <label style={{ fontSize: 12 }}>Opacity ({theme.opacity.toFixed(2)})
          <input type="range" min={0.4} max={1} step={0.01} value={theme.opacity} onChange={(e) => updateTheme({ opacity: Number(e.target.value) })} style={{ width: "100%" }} />
        </label>
        <label style={{ fontSize: 12 }}>Safe Zone
          <select value={theme.safeZone} onChange={(e) => updateTheme({ safeZone: e.target.value as ThemeTokens["safeZone"] })} style={{ width: "100%", padding: 6, marginTop: 4, background: "#0f172a", color: "#fff", border: "1px solid #334155", borderRadius: 6 }}>
            <option value="reels">Instagram Reels</option>
            <option value="shorts">YouTube Shorts</option>
            <option value="tiktok">TikTok</option>
            <option value="clean">Clean</option>
          </select>
        </label>

        <div style={{ fontSize: 13, fontWeight: 700, marginTop: 6 }}>Audio Mixer</div>
        <label style={{ fontSize: 12 }}>Music Bed ({theme.musicDb} dB)
          <input type="range" min={-40} max={-6} value={theme.musicDb} onChange={(e) => updateTheme({ musicDb: Number(e.target.value) })} style={{ width: "100%" }} />
        </label>
        <label style={{ fontSize: 12 }}>SFX ({theme.sfxDb} dB)
          <input type="range" min={-36} max={-6} value={theme.sfxDb} onChange={(e) => updateTheme({ sfxDb: Number(e.target.value) })} style={{ width: "100%" }} />
        </label>

        <div style={{ fontSize: 13, fontWeight: 700, marginTop: 6 }}>Save & Export</div>
        <input value={customThemeName} onChange={(e) => setCustomThemeName(e.target.value)} style={{ width: "100%", padding: 6, background: "#0f172a", color: "#fff", border: "1px solid #334155", borderRadius: 6 }} />
        <button
          onClick={() => downloadJson(`${customThemeName.toLowerCase().replace(/\s+/g, "-")}.json`, { ...theme, name: customThemeName })}
          style={{ padding: 10, borderRadius: 8, border: "none", background: theme.accent, color: "#020617", fontWeight: 700, cursor: "pointer" }}
        >
          Export Theme JSON
        </button>
        <div style={{ fontSize: 11, color: "#64748b" }}>
          Caption: ({theme.captionX}, {theme.captionY}) • Render with:<br />
          <code>python3 scripts/zhs_reel.py render project.json out-v02</code>
        </div>
      </aside>
    </div>
  );
}
