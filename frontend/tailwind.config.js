export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: { extend: {
    colors: { navy: { 950: '#050b1a', 900: '#0a1428', 800: '#0f1d3a', 700: '#162a52' }, accent: { DEFAULT: '#3b82f6', soft: '#60a5fa' } },
    fontFamily: { sans: ['"Plus Jakarta Sans"', 'system-ui', 'sans-serif'] },
  } },
  plugins: [],
}
