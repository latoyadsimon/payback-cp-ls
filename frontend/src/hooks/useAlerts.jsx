import { useCallback, useEffect, useRef, useState } from "react";
import { useLocation } from "react-router";
import { api } from "../utilities";

// Day 5: asks Django for unread notifications every 15 seconds, so alerts show up
// without a refresh. Returns:
//   unread     how many are unread (for the Alerts count in the NavBar)
//   toasts     the newest ones that arrived since the last check (for the pop-ups)
//   dismiss    closes one pop-up
//   refreshKey goes up by 1 whenever something new arrives; pages put it in their
//              useEffect dependencies, so they load their data again by themselves
//   checkNow   checks right away (after marking alerts read, for example)
const CHECK_EVERY_MS = 15000;

export function useAlerts(user) {
  const userId = user?.id;
  const [unread, setUnread] = useState(0);
  const [toasts, setToasts] = useState([]);
  const [refreshKey, setRefreshKey] = useState(0);
  const [checks, setChecks] = useState(0); // bumped by checkNow()
  const location = useLocation();
  // The ids we've already seen, and whose they are. A ref keeps them between renders
  // without causing a render. null means "nothing checked yet for this user".
  const seen = useRef(null);

  useEffect(() => {
    if (!userId) return; // logged out: nothing to check
    let ignore = false; // react.dev: ignore answers that arrive after this effect was cleaned up

    async function check() {
      if (document.hidden) return; // the tab isn't visible: wait until it is
      try {
        const response = await api.get("notifications/", { params: { unread: "true" } });
        if (ignore) return;
        const notes = response.data;
        const firstCheck = seen.current?.userId !== userId;
        if (firstCheck) seen.current = { userId, ids: new Set() };
        // The first check only remembers what's already there: no pop-ups for old alerts.
        const fresh = firstCheck ? [] : notes.filter((note) => !seen.current.ids.has(note.id));
        notes.forEach((note) => seen.current.ids.add(note.id));
        setUnread(notes.length);
        if (fresh.length > 0) {
          setToasts((current) => [...fresh, ...current].slice(0, 3)); // at most 3 on screen
          setRefreshKey((key) => key + 1);
        }
      } catch {
        // A network blip or an expired session: just try again at the next check.
      }
    }

    check();
    const timer = setInterval(check, CHECK_EVERY_MS);
    document.addEventListener("visibilitychange", check); // back on the tab: check right away
    return () => {
      ignore = true;
      clearInterval(timer);
      document.removeEventListener("visibilitychange", check);
    };
  }, [userId, location.pathname, checks]);

  // useCallback: the same function every render, so each pop-up's 8-second timer isn't restarted. Review this to make sure you understand.
  const dismiss = useCallback((id) => {
    setToasts((current) => current.filter((note) => note.id !== id));
  }, []);

  function checkNow() {
    setChecks((count) => count + 1);
  }

  // Logged out: show nothing, even if old values are still in state.
  if (!userId) return { unread: 0, toasts: [], dismiss, refreshKey, checkNow };
  return { unread, toasts, dismiss, refreshKey, checkNow };
}