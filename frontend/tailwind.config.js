/**
 * Tailwind build configuration — replaces the runtime CDN (cdn.tailwindcss.com).
 * Theme values are copied verbatim from the former inline `tailwind.config`
 * in templates/base.html so the visual design is unchanged.
 *
 * `content` also scans Python files because several management commands and
 * migrations write HTML (with Tailwind classes) into the database
 * (e.g. Service.full_description). Rich text typed later in the admin should
 * reuse classes already present in the site, or the CSS must be rebuilt.
 */
module.exports = {
  content: [
    '../templates/**/*.html',
    '../apps/**/templates/**/*.html',
    '../static/js/**/*.js',
    '../apps/**/*.py',
  ],
  safelist: [
    // Classes toggled by inline scripts / generated server-side
    'hidden', 'flex', 'block', 'opacity-0', 'opacity-100', 'translate-y-0',
    'translate-y-4', 'translate-y-full', 'translate-x-full', 'pointer-events-none',
    'pointer-events-auto', 'scrolled', 'is-visible', 'rtl',
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#3D8EB9', light: '#E8F4F8', dark: '#2A6A8A',
          50: '#E8F4F8', 100: '#D0E9F1', 200: '#A1D3E3', 300: '#72BDD5', 400: '#4FAAC7',
          500: '#3D8EB9', 600: '#2A6A8A', 700: '#1C4A5D', 800: '#13313E', 900: '#0A191F',
        },
        accent: { DEFAULT: '#F5C99B', dark: '#E8A862', light: '#FEF5EB' },
        dark: { DEFAULT: '#3A2E2E', light: '#5A4E4E' },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        display: ['Playfair Display', 'Georgia', 'serif'],
      },
    },
  },
  plugins: [],
};
