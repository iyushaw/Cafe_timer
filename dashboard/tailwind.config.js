/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        cafe: {
          green: '#10b981',
          blue: '#3b82f6',
          red: '#ef4444',
          slate: '#0f172a',
        },
      },
    },
  },
  plugins: [],
}
