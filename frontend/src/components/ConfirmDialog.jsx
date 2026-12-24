import { useEffect, useRef } from "react";
import { buttonDanger, buttonPrimary, buttonSecondary } from "./ui";

// Day 4: the pop-up itself. Pages don't use it directly: they call useConfirm() (hooks/useConfirm.jsx).
export default function ConfirmDialog({ request, onAnswer }) {
  const dialogRef = useRef(null);

  // Opening a <dialog> is a browser API call, not React state: this effect keeps the two in step
  // (react.dev: effects are for syncing with something outside React).
  useEffect(() => {
    const dialog = dialogRef.current;
    if (request && !dialog.open) dialog.showModal();
    if (!request && dialog.open) dialog.close();
  }, [request]);

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="confirm-title"
      aria-describedby="confirm-message"
      // Esc closes a dialog by itself. Treat it as "Go back" so the promise still gets an answer.
      onCancel={(event) => {
        event.preventDefault();
        onAnswer(false);
      }}
      className="m-auto max-w-md rounded-xl bg-sticker p-6 text-asphalt shadow-xl backdrop:bg-asphalt/80"
    >
      {request && (
        <>
          <h2 id="confirm-title" className="text-xl font-bold">{request.title}</h2>
          <p id="confirm-message" className="mt-2">{request.message}</p>
          <div className="mt-6 flex flex-wrap justify-end gap-3">
            {/* autoFocus on the SAFE button: pressing Enter by accident only closes the box. */}
            <button type="button" autoFocus className={buttonSecondary} onClick={() => onAnswer(false)}>
              Go back
            </button>
            <button type="button" className={request.danger ? buttonDanger : buttonPrimary} onClick={() => onAnswer(true)}>
              {request.confirmLabel}
            </button>
          </div>
        </>
      )}
    </dialog>
  );
}