/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        headline: ['Hanken Grotesk', 'Inter', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      colors: {
        background: '#f4f9f4',       // Fresh light green/mint canvas
        surface: {
          DEFAULT: '#ffffff',        // Crisp white card
          low: '#f8faf8',
          container: '#ffffff',
          high: '#eef6ef',
          highest: '#e2f0e4',
          variant: '#e6f4e8',
        },
        primary: {
          DEFAULT: '#059669',        // Fresh Emerald Green
          hover: '#047857',
          container: '#10b981',
          light: '#34d399',
          dim: '#ecfdf5',
          glow: 'rgba(5, 150, 105, 0.25)',
        },
        secondary: {
          DEFAULT: '#0d9488',        // Teal accent
          dim: '#f0fdfa',
          container: '#ccfbf1',
        },
        on: {
          surface: '#111827',        // Deep high-contrast dark text
          'surface-variant': '#475569',
          background: '#0f172a',
        },
        outline: {
          DEFAULT: '#cbd5e1',
          variant: '#e2e8f0',
        },
      },
      boxShadow: {
        'glass-panel': '0 4px 20px -2px rgba(5, 150, 105, 0.08), 0 2px 6px -1px rgba(0, 0, 0, 0.03)',
        'btn-glow': '0 4px 14px rgba(5, 150, 105, 0.35)',
        'primary-glow': '0 0 32px rgba(5, 150, 105, 0.15)',
      },
      maxWidth: {
        'container-max': '1280px',
      }
    },
  },
  plugins: [],
}
