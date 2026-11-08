// Single place that decides where the backend lives.
// Local dev  -> falls back to http://127.0.0.1:8000/api/v1
// Production -> set VITE_API_URL in Vercel, e.g. https://texlify-backend.onrender.com/api/v1
const raw = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1'

export const API_BASE_URL = raw.replace(/\/+$/, '')
// Backend origin without /api/v1 (used for image URLs)
export const API_ORIGIN   = API_BASE_URL.replace(/\/api\/v1$/, '')
