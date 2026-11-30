/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        display: ["Plus Jakarta Sans", "Inter", "system-ui", "sans-serif"],
      },
      colors: {
        navy: {
          900: "#0B1530",
          800: "#12234D",
          700: "#1E3A8A",
        },
      },
      boxShadow: {
        card: "0 1px 3px 0 rgba(15, 23, 42, 0.05), 0 6px 20px -4px rgba(15, 23, 42, 0.06)",
        glow: "0 10px 30px -8px rgba(79, 70, 229, 0.35)",
      },
    },
  },
  plugins: [],
};
