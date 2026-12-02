const PRODUCTION_API_BASE_URL = "https://upes-courses-through-notes-and-codes-1.onrender.com/api";
const DEVELOPMENT_API_BASE_URL = "http://localhost:8000/api";

/** Backend base URL; override with VITE_API_URL. Only the contact form uses it. */
export const API_BASE_URL: string =
  import.meta.env.VITE_API_URL || (import.meta.env.DEV ? DEVELOPMENT_API_BASE_URL : PRODUCTION_API_BASE_URL);
