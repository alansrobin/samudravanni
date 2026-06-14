# ⚛️ SamudraVaani Frontend

> Offline-first React PWA with Leaflet maps and Malayalam i18n

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| **Framework** | React 18 |
| **Build Tool** | Vite 7 |
| **Styling** | Tailwind CSS 3 + custom ocean theme |
| **Maps** | Leaflet + react-leaflet |
| **Icons** | Lucide React |
| **Offline** | IndexedDB (idb library) + Service Worker (Workbox) |
| **HTTP** | Axios with JWT interceptor |
| **PWA** | vite-plugin-pwa (auto-update) |
| **i18n** | Custom React Context (Malayalam + English) |

---

## Setup

```bash
npm install
npm run dev         # Dev server at http://localhost:5173
npm run build       # Production build to dist/
npm run preview     # Preview production build
```

The Vite dev server proxies `/api/*` requests to the backend at `http://localhost:8001`.

---

## Project Structure

```
frontend/
├── public/
│   ├── favicon.ico
│   └── icons/
│       ├── icon-192.png
│       └── icon-512.png
├── src/
│   ├── components/
│   │   ├── Navbar.jsx           # Bottom navigation bar (mobile-first)
│   │   ├── ZoneCard.jsx         # Zone detail card (probability, safety, economics)
│   │   ├── OfflineBanner.jsx    # Offline status indicator
│   │   └── LoadingSpinner.jsx   # Ocean-themed spinner animation
│   ├── pages/
│   │   ├── Dashboard.jsx        # Main page — Leaflet map + zone overlays
│   │   ├── CatchLog.jsx         # Log catches with map picker
│   │   ├── Login.jsx            # Authentication
│   │   ├── Register.jsx         # New account (port, boat type)
│   │   └── Settings.jsx         # Language, sync, profile, logout
│   ├── services/
│   │   ├── api.js               # Axios client + JWT interceptor
│   │   └── auth.js              # Login/register/logout + token storage
│   ├── db/
│   │   └── offlineDb.js         # IndexedDB: zone cache + catch queue
│   ├── i18n/
│   │   ├── i18n.jsx             # React context provider + useI18n hook
│   │   ├── ml.js                # Malayalam translations
│   │   └── en.js                # English translations
│   ├── App.jsx                  # Root: routes, auth guard, offline detection
│   ├── main.jsx                 # Entry point (BrowserRouter + StrictMode)
│   └── index.css                # Global styles, glassmorphism, animations
├── index.html                   # HTML template
├── vite.config.js               # Vite + PWA + API proxy
├── tailwind.config.js           # Ocean-themed design system
├── postcss.config.js
└── package.json
```

---

## Pages

### Dashboard (`/`)
- Full-screen Leaflet map centered on Kerala coast
- Color-coded zone polygons (green = safe, amber = moderate, red = dangerous)
- Sidebar with scrollable zone cards showing probability, SST, wind, waves, profit
- Click a zone card → map flies to that location
- Falls back to IndexedDB cached zones when offline

### Catch Log (`/catch`)
- Tap the map to set catch location (or auto-detect via GPS)
- Select species (Sardine, Mackerel, Tuna, Seer Fish, Prawns, etc.)
- Enter weight in kg + optional notes
- If offline → queued in IndexedDB, synced later
- Scrollable catch history list

### Settings (`/settings`)
- Language toggle: മലയാളം ↔ English
- Manual sync trigger with queue count indicator
- User profile display
- About section + logout

---

## Offline Behavior

| Feature | Online | Offline |
|---------|--------|---------|
| Prediction zones | Fetched from API | Served from IndexedDB cache |
| Catch logging | Posted to API directly | Queued in IndexedDB |
| Sync | Instant | Auto-triggers on reconnect |
| Map tiles | Fetched from OSM | Served from CacheFirst SW |
| Banner | Hidden | Amber "Offline" banner shown |

---

## Design System

The UI uses a dark ocean theme with glassmorphism:

- **Background**: `#0f172a` (slate-900)
- **Accent**: Ocean blue gradient (`#0ea5e9` → `#0c4a6e`)
- **Glass panels**: `rgba(255,255,255,0.05)` with backdrop blur
- **Fonts**: Inter (UI) + Noto Sans Malayalam (regional text)
- **Animations**: Fade-in, slide-up, pulse glow, spin

---

## PWA Features

- **Installable**: Add to Home Screen on mobile devices
- **Service Worker**: Workbox-powered with StaleWhileRevalidate for API, CacheFirst for map tiles
- **Precaching**: HTML, CSS, JS, favicon, icons (716 KB total)
- **Manifest**: Portrait orientation, standalone display, ocean theme colors
