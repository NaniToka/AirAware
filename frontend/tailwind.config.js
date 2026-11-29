/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        cream: {
          50: "#ffffff",
          100: "#f4ece2",
          200: "#ebe0d2",
          300: "#d9c5b0",
          400: "#c4a98e",
        },
        brown: {
          50: "#fbf6f0",
          100: "#f3e5d7",
          200: "#e4cbb4",
          300: "#cca888",
          400: "#a97955",
          500: "#88512f",
          600: "#6b3519",
          700: "#542811",
          800: "#462210",
          900: "#3b1f11",
          950: "#241108",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "monospace"],
      },
    },
  },
  plugins: [],
};
