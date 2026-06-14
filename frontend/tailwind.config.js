/** @type {import('tailwindcss').Config} */
export default {
    content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
    theme: {
        extend: {
            fontFamily: {
                sans: ['Inter', 'Noto Sans Malayalam', 'sans-serif'],
            },
            colors: {
                ocean: {
                    50: '#f0f9ff',
                    100: '#e0f2fe',
                    200: '#bae6fd',
                    300: '#7dd3fc',
                    400: '#38bdf8',
                    500: '#0ea5e9',
                    600: '#0284c7',
                    700: '#0369a1',
                    800: '#075985',
                    900: '#0c4a6e',
                    950: '#082f49',
                },
                danger: '#ef4444',
                caution: '#f59e0b',
                safe: '#22c55e',
            },
            backgroundImage: {
                'ocean-gradient': 'linear-gradient(135deg, #082f49 0%, #0c4a6e 40%, #075985 100%)',
                'card-glow': 'linear-gradient(135deg, rgba(14,165,233,0.15), rgba(6,182,212,0.05))',
            },
            boxShadow: {
                'ocean': '0 0 30px rgba(14,165,233,0.15), 0 4px 20px rgba(0,0,0,0.4)',
                'zone': '0 0 20px rgba(34,197,94,0.2)',
                'danger': '0 0 20px rgba(239,68,68,0.3)',
            },
            animation: {
                'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
                'wave': 'wave 2s ease-in-out infinite',
                'fade-in': 'fadeIn 0.5s ease-out',
                'slide-up': 'slideUp 0.4s ease-out',
            },
            keyframes: {
                wave: {
                    '0%, 100%': { transform: 'translateY(0)' },
                    '50%': { transform: 'translateY(-6px)' },
                },
                fadeIn: {
                    from: { opacity: '0' },
                    to: { opacity: '1' },
                },
                slideUp: {
                    from: { opacity: '0', transform: 'translateY(20px)' },
                    to: { opacity: '1', transform: 'translateY(0)' },
                },
            },
        },
    },
    plugins: [],
}
