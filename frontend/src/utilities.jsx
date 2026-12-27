// Day 4: everything that talks to the Django API lives in this one file.
import axios from "axios";

// ---------------------------------------------------------------------------
// 1. One axios instance for the whole app
// ---------------------------------------------------------------------------
// baseURL "/api/v1/" means api.get("debts/") calls /api/v1/debts/ on the SAME
// address the page came from. Nginx passes /api/ on to Django, on your laptop and on EC2.
// withCredentials: true tells the browser to send our HttpOnly JWT cookies.
export const api = axios.create({
  baseURL: "/api/v1/",
  withCredentials: true,
});

// ---------------------------------------------------------------------------
// 2. The refresh interceptor
// ---------------------------------------------------------------------------
// The access cookie lives 15 minutes. When a request comes back 401, we ask
// Django for new tokens ONCE (using the refresh cookie) and replay the request.
// The user never notices. If the refresh fails too, they really are logged out.
let refreshPromise = null;

// Like the curriculum's refreshAccessToken(): it uses plain axios, NOT `api`, so a
// failed refresh can never trigger the interceptor again.
function refreshAccessToken() {
  // Share one refresh between requests that fail at the same moment. With
  // rotation + blacklist on, two refreshes at once would cancel each other.
  if (!refreshPromise) {
    refreshPromise = axios.post("/api/v1/auth/refresh/", {}, { withCredentials: true }).finally(() => {
      refreshPromise = null;
    });
  }
  return refreshPromise;
}

api.interceptors.response.use(
  (response) => response, // success: pass it through untouched
  async (error) => {
    const original = error.config;
    const isAuthCall = original?.url?.startsWith("auth/"); // login/refresh/logout: never retry these
    if (error.response?.status === 401 && original && !original._retry && !isAuthCall) {
      original._retry = true; // a flag so we only ever retry a request once
      try {
        await refreshAccessToken();
        return api(original); // replay the request with the new access cookie
      } catch {
        return Promise.reject(error); // refresh failed: give the caller the original 401
      }
    }
    return Promise.reject(error);
  }
);

// ---------------------------------------------------------------------------
// 3. Auth helpers (same names as the course: signUp / logIn / logOut / confirmation)
// ---------------------------------------------------------------------------
export async function userSignUp(form) {
  const response = await api.post("auth/register/", form);
  return response.data.user;
}

export async function userLogIn(email, password) {
  const response = await api.post("auth/login/", { email, password });
  return response.data.user;
}


// Day 5: the "Try the demo" button. Django logs the visitor in as the shared demo account.
export async function userDemoLogIn() {
  const response = await api.post("auth/demo/");
  return response.data.user;
}


export async function userLogOut() {
  try {
    await api.post("auth/logout/");
  } catch {
    // Already logged out on the server? The cookies are cleared either way.
  }
  return null;
}

// Runs when the app first loads (the router's loader): "is someone logged in?"
export async function userConfirmation() {
  try {
    const response = await api.get("users/me/");
    return response.data;
  } catch {
    return null; // 401 even after a refresh attempt: nobody is logged in
  }
}

// ---------------------------------------------------------------------------
// 4. Small helpers used by many pages
// ---------------------------------------------------------------------------

// Turns a DRF error into { field: "message" }, plus "detail" for general errors.
// DRF sends {"amount": ["Ensure this value is greater than 0."]} or {"detail": "..."}.
export function readErrors(error) {
  const data = error.response?.data;
  if (!data || typeof data !== "object") {
    return { detail: "Something went wrong. Check your connection and try again." };
  }
  const errors = {};
  for (const [field, value] of Object.entries(data)) {
    errors[field] = Array.isArray(value) ? value.join(" ") : String(value);
  }
  return errors;
}

// "35.5", "USD" -> "$35.50". Intl knows every currency's symbol and decimals.
export function formatMoney(amount, currency = "USD") {
  const number = Number(amount);
  try {
    return new Intl.NumberFormat("en-US", { style: "currency", currency }).format(number);
  } catch {
    return `${number.toFixed(2)} ${currency}`; // an unusual code Intl doesn't know
  }
}

// "2026-12-24" -> "Dec 24, 2026". Built from the parts so the time zone can't shift the day.
export function formatDate(isoDate) {
  const [year, month, day] = isoDate.slice(0, 10).split("-").map(Number);
  return new Date(year, month - 1, day).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

// Today as "YYYY-MM-DD" in the user's own time zone (for <input type="date">).
export function todayISO() {
  const now = new Date();
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 10);
}

// External API #3: DiceBear avatars. No key and no server code: the browser
// loads the picture straight from DiceBear. The same @tag always draws the same face.
export function avatarUrl(tag) {
  return `https://api.dicebear.com/9.x/thumbs/svg?seed=${encodeURIComponent(tag)}`;
}

export const CURRENCIES = ["USD", "EUR", "GBP", "CAD", "MXN", "JPY", "INR", "NGN", "JMD", "AUD"];