/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        edge: {
          // ── PURE BLACK THEME ──────────────────────────────────
          950: '#000000',   // deepest background — true black
          900: '#0a0a0a',   // sidebar / card background
          850: '#111111',   // elevated surface / input fields
          800: '#1a1a1a',   // borders / dividers
          700: '#262626',   // interactive hover surface
          600: '#333333',   // secondary border
          // ── ACCENT PALETTE ───────────────────────────────────
          accent:  '#38bdf8',  // sky blue primary CTA
          glow:    '#0284c7',  // deeper sky
          teal:    '#14b8a6',  // success / highlight
          alert:   '#f43f5e',  // danger / alert
          warning: '#f59e0b',  // warning amber
          success: '#10b981',  // green success
        }
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'Menlo', 'Consolas', 'monospace'],
        sans: ['Inter', 'system-ui', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
