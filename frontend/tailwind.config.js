/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'dark-bg': '#0f1419',
        'dark-card': '#1a1e23',
        'dark-border': '#2d3139',
        'accent-green': '#00c853',
        'accent-red': '#ff1744',
        'accent-blue': '#2196f3',
        'text-primary': '#e4e6eb',
        'text-secondary': '#9ca3af'
      }
    },
  },
  plugins: [],
}
