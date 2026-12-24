// Shows the error for one form field, right next to it (style guide: accessibility).
export default function FieldError({ errors, name }) {
  if (!errors?.[name]) return null;
  return (
    <p id={`${name}-error`} role="alert" className="mt-1 text-sm font-semibold text-coral">
      {errors[name]}
    </p>
  );
}