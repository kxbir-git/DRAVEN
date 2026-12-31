/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        navy: {
          950: "#0B0F19",
          900: "#111827",
          850: "#161F33",
          800: "#1E293B",
        },
        neon: {
          blue: "#3B82F6",
          purple: "#8B5CF6",
          green: "#10B981",
          pink: "#EC4899",
          orange: "#F59E0B",
        },
      },
      fontFamily: {
        sans: ["Space Grotesk", "Inter", "system-ui", "sans-serif"],
        display: ["Orbitron", "Space Grotesk", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      boxShadow: {
        card: "0 10px 30px -10px rgba(0, 0, 0, 0.55)",
        glowBlue: "0 0 24px rgba(59, 130, 246, 0.25)",
        glowPurple: "0 0 24px rgba(139, 92, 246, 0.25)",
      },
    },
  },
  plugins: [],
};
