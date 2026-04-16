export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  safelist: [
    {
      pattern: /(bg|border|text)-(red|orange|purple|emerald|blue|yellow)-(400|500|600|900)/,
    },
    'border-red-500/20', 'border-red-500/40', 'border-orange-500/20', 'border-orange-500/40',
    'bg-red-500/5', 'bg-red-500/10', 'bg-red-500/20', 'bg-orange-500/5', 'bg-orange-500/10',
    'bg-red-900/20', 'bg-emerald-500/10', 'border-emerald-500/20', 'bg-purple-500/10', 'border-purple-500/20',
    'shadow-[0_0_10px_rgba(168,85,247,0.5)]',
    'from-purple-600', 'to-purple-400', 'from-emerald-600', 'to-emerald-400', 'from-red-600', 'to-red-400', 'from-orange-600', 'to-orange-400'
  ],
  theme: {
    extend: {},
  },
  plugins: [],
};