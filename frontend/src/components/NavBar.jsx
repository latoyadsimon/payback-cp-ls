// import { useEffect, useState } from "react";
// import { Link, NavLink, useLocation } from "react-router";
// import { api, userLogOut } from "../utilities";
import { Link, NavLink } from "react-router";
import { userLogOut } from "../utilities";



const linkClass = ({ isActive }) =>
  `rounded px-2 py-1 text-sm font-semibold ${isActive ? "bg-lime text-asphalt" : "hover:text-lime"}`;

// export default function NavBar({ user, setUser }) {
// Day 5: App's useAlerts() now counts the unread alerts (every 15 seconds and on every page change).
export default function NavBar({ user, setUser, unread }) {
//   const [unread, setUnread] = useState(0);
//   const location = useLocation();

//   // Re-count unread notifications whenever the page changes.
//   useEffect(() => {
//     if (!user) return;
//     let ignore = false; // react.dev: ignore an old answer that arrives after a newer request
//     api
//       .get("notifications/", { params: { unread: "true" } })
//       .then((response) => !ignore && setUnread(response.data.length))
//       .catch(() => !ignore && setUnread(0));
//     return () => {
//       ignore = true;
//     };
//   }, [user, location.pathname]);

  async function handleLogOut() {
    await userLogOut(); // Django blacklists the refresh token and clears the cookies
    setUser(null); // App sees "no user on a private page" and sends us to "/"
  }

  return (
    <header className="border-b border-white/10">
      <nav className="mx-auto flex max-w-3xl flex-wrap items-center gap-2 px-4 py-3" aria-label="Main">
        <Link to={user ? "/dashboard" : "/"} className="mr-auto font-marker text-2xl text-lime">
          Payback
        </Link>
        {user ? (
          <>
            <NavLink to="/dashboard" className={linkClass}>Home</NavLink>
            <NavLink to="/debts/owed" className={linkClass}>I owe</NavLink>
            <NavLink to="/debts/lent" className={linkClass}>Owed to me</NavLink>
            <NavLink to="/search" className={linkClass}>Search</NavLink>
            <NavLink to="/notifications" className={linkClass}>
              Alerts{unread > 0 && <span className="ml-1 rounded-full bg-coral px-1.5 text-xs text-asphalt">{unread}</span>}
            </NavLink>
            <NavLink to="/settings" className={linkClass}>Settings</NavLink>
            <button onClick={handleLogOut} className="rounded px-2 py-1 text-sm font-semibold hover:text-coral">
              Log out
            </button>
          </>
        ) : (
          <>
            <NavLink to="/login" className={linkClass}>Log in</NavLink>
            <NavLink to="/signup" className={linkClass}>Sign up</NavLink>
          </>
        )}
      </nav>
    </header>
  );
}