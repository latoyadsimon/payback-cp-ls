import { useState } from "react";
import { Navigate, Outlet, useLoaderData, useLocation } from "react-router";
import AlertToasts from "./components/AlertToasts";
import NavBar from "./components/NavBar";
import { useAlerts } from "./hooks/useAlerts";

// Pages anyone can see. Every other page needs a logged-in user.
const nullUserUrls = ["/", "/login", "/signup"];



export default function App() {
  // The router's loader (userConfirmation) already asked Django "who am I?".
  const [user, setUser] = useState(useLoaderData());
  const location = useLocation();
  const isPublic = nullUserUrls.includes(location.pathname);

  // Day 5: checks for new alerts every 15 seconds (hooks are called before any early return).
  const { unread, toasts, dismiss, refreshKey, checkNow } = useAlerts(user);


  // The curriculum's redirect rules, checked while rendering (react.dev: "You Might
  // Not Need an Effect"), so a private page never flashes on screen for a logged-out user.
  if (user && isPublic) return <Navigate to="/dashboard" replace />;
  if (!user && !isPublic) return <Navigate to="/" replace />;

  return (
    <>
      <NavBar user={user} setUser={setUser} unread={unread} />
      {/* Day 5: everyone shares the demo account, so say so on every page */}
      {user?.is_demo && (
        <p role="status" className="bg-grape px-4 py-2 text-center text-sm font-semibold text-asphalt">
          You're in the demo account. Click anything: the sample data resets every night.
          Log out to make your own account.
        </p>
      )}
      <main className="mx-auto max-w-3xl px-4 py-8">
        {/* Every page can read { user, setUser, refreshKey, checkNow } with useOutletContext() */}
        <Outlet context={{ user, setUser, refreshKey, checkNow }} />
      </main>
      <AlertToasts toasts={toasts} dismiss={dismiss} onOpened={checkNow} />

    </>
  );
}