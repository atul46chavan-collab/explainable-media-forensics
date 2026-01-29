/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                forensic: {
                    bg: "#05070a",
                    card: "#0d1117",
                    border: "#1e293b",
                    accent: "#38bdf8",
                    glow: "rgba(56, 189, 248, 0.15)",
                    success: "#10b981",
                    danger: "#ef4444",
                    text: {
                        primary: "#f8fafc",
                        secondary: "#94a3b8",
                        muted: "#64748b"
                    }
                }
            },
            fontFamily: {
                mono: ['Space Mono', 'monospace'],
                sans: ['Inter', 'sans-serif'],
            },
            boxShadow: {
                'glow': '0 0 15px rgba(56, 189, 248, 0.2)',
                'glow-lg': '0 0 25px rgba(56, 189, 248, 0.3)',
            },
            backgroundImage: {
                'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
            }
        },
    },
    plugins: [],
}
