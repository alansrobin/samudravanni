import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
    plugins: [
        react(),
        VitePWA({
            registerType: 'autoUpdate',
            includeAssets: ['favicon.ico', 'icons/*.png'],
            manifest: {
                name: 'SamudraVaani — സമുദ്രവാണി',
                short_name: 'SamudraVaani',
                description: 'AI-powered offshore fishing zone predictor for Kerala fishermen',
                theme_color: '#0c4a6e',
                background_color: '#0f172a',
                display: 'standalone',
                orientation: 'portrait',
                start_url: '/',
                icons: [
                    { src: '/icons/icon-192.png', sizes: '192x192', type: 'image/png' },
                    { src: '/icons/icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'any maskable' }
                ]
            },
            workbox: {
                globPatterns: ['**/*.{js,css,html,ico,png,svg,woff2}'],
                runtimeCaching: [
                    {
                        // Prediction zones — serve from cache, update in background
                        urlPattern: ({ url }) => url.pathname.startsWith('/api/prediction/zones'),
                        handler: 'StaleWhileRevalidate',
                        options: {
                            cacheName: 'prediction-zones-cache',
                            expiration: { maxEntries: 10, maxAgeSeconds: 6 * 60 * 60 }
                        }
                    },
                    {
                        // OpenStreetMap tiles — cache aggressively for offline map viewing
                        urlPattern: ({ url }) => url.hostname.endsWith('tile.openstreetmap.org'),
                        handler: 'CacheFirst',
                        options: {
                            cacheName: 'map-tiles-cache',
                            expiration: { maxEntries: 500, maxAgeSeconds: 7 * 24 * 60 * 60 }
                        }
                    }
                ]
            }
        })
    ],
    server: {
        proxy: {
            '/api': {
                target: 'http://localhost:8001',
                changeOrigin: true
            }
        }
    }
})
