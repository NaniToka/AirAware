/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        cream: {
          50: "#ffffff",
          100: "#faf7f2",
          200: "#f3ece3",
          300: "#e6dacb",
          400: "#d1bfa9",
        },
        brown: {
          50: "#fdf8f3",
          100: "#f5eae0",
          200: "#e8d3bf",
          300: "#d1b093",
          400: "#b27e58",
          500: "#935a36",
          600: "#7c4222",
          700: "#633219",
          800: "#492412",
          900: "#2e170b",
          950: "#1d0e06",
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
