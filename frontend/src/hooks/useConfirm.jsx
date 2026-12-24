import { useState } from "react";
import ConfirmDialog from "../components/ConfirmDialog";

// Day 4: an "Are you sure?" step before any action that changes money, a dispute or a block.
//
// Usage in a page:
//   const [confirm, confirmDialog] = useConfirm();
//   if (!(await confirm({ title: "Accept this debt?", message: "...", confirmLabel: "Yes, accept" }))) return;
//   ...and put {confirmDialog} somewhere in the page's JSX.
//
// confirm() returns a Promise that resolves to true (confirmed) or false (Go back / Esc).
export function useConfirm() {
  const [request, setRequest] = useState(null); // { title, message, confirmLabel, danger, resolve }

  function confirm(options) {
    return new Promise((resolve) => setRequest({ ...options, resolve }));
  }

  function answer(yes) {
    request.resolve(yes);
    setRequest(null);
  }

  return [confirm, <ConfirmDialog key="confirm" request={request} onAnswer={answer} />];
}