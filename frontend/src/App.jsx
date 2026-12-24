import { useState } from "react";
import { Navigate, Outlet, useLoaderData, useLocation } from "react-router";
import NavBar from "./components/NavBar";

// Pages anyone can see. Every other page needs a logged-in user.
const nullUserUrls = ["/", "/login", "/signup"];

export default function App() {
  // The router's loader (userConfirmation) already asked Django "who am I?".
  const [user, setUser] = useState(useLoaderData());
  const location = useLocation();
  const isPublic = nullUserUrls.includes(location.pathname);

  // The curriculum's redirect rules, checked while rendering (react.dev: "You Might
  // Not Need an Effect"), so a private page never flashes on screen for a logged-out user.
  if (user && isPublic) return <Navigate to="/dashboard" replace />;
  if (!user && !isPublic) return <Navigate to="/" replace />;

  return (
    <>
      <NavBar user={user} setUser={setUser} />
      <main className="mx-auto max-w-3xl px-4 py-8">
        {/* Every page can read { user, setUser } with useOutletContext() */}
        <Outlet context={{ user, setUser }} />
      </main>
    </>
  );
}