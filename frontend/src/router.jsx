import { createBrowserRouter } from "react-router";
import App from "./App";
import { userConfirmation } from "./utilities";
import BlockedUsersPage from "./pages/BlockedUsersPage";
import DashboardPage from "./pages/DashboardPage";
import DebtDetailsPage from "./pages/DebtDetailsPage";
import DebtFormPage from "./pages/DebtFormPage";
import DebtListPage from "./pages/DebtListPage";
import LandingPage from "./pages/LandingPage";
import LogInPage from "./pages/LogInPage";
import NotFoundPage from "./pages/NotFoundPage";
import NotificationsPage from "./pages/NotificationsPage";
import RecordRepaymentPage from "./pages/RecordRepaymentPage";
import SearchPage from "./pages/SearchPage";
import SettingsPage from "./pages/SettingsPage";
import SignUpPage from "./pages/SignUpPage";

const router = createBrowserRouter([
  {
    path: "/",
    element: <App />,
    loader: userConfirmation, // runs before App renders: who is logged in?
    children: [
      {
        // A route with no path, like the curriculum: if a page crashes, the error page
        // shows INSIDE App's <Outlet />, so the NavBar stays on screen.
        errorElement: <NotFoundPage />,
        children: [
          { index: true, element: <LandingPage /> },
          { path: "signup", element: <SignUpPage /> },
          { path: "login", element: <LogInPage /> },
          { path: "dashboard", element: <DashboardPage /> },
          { path: "debts/owed", element: <DebtListPage role="owe" /> },
          { path: "debts/lent", element: <DebtListPage role="owed" /> },
          { path: "debts/new", element: <DebtFormPage /> },
          { path: "debts/:id", element: <DebtDetailsPage /> },
          { path: "debts/:id/edit", element: <DebtFormPage /> },
          { path: "debts/:id/repay", element: <RecordRepaymentPage /> },
          { path: "search", element: <SearchPage /> },
          { path: "notifications", element: <NotificationsPage /> },
          { path: "settings", element: <SettingsPage /> },
          { path: "settings/safety", element: <BlockedUsersPage /> },
          { path: "*", element: <NotFoundPage /> },
        ],
      },
    ],
  },
]);

export default router;