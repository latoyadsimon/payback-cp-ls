// Shows the error for one form field, right next to it (style guide: accessibility).
// The coral is in the bar and tint: coral words are too faint to read on a cream card.
export default function FieldError({ errors, name }) {
  if (!errors?.[name]) return null;
  return (
    <p id={`${name}-error`} role="alert" className="mt-1 rounded-r border-l-4 border-coral bg-coral/15 px-2 py-1 text-sm font-semibold text-asphalt">
      {errors[name]}
    </p>
  );
}