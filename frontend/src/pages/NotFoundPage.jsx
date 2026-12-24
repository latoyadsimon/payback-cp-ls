import { Link } from "react-router";

export default function NotFoundPage() {
  return (
    <section className="py-16 text-center">
      <h1 className="font-marker text-5xl text-coral">404</h1>
      <p className="mt-4">That page doesn't exist, or it isn't yours to see.</p>
      <Link to="/" className="mt-6 inline-block font-semibold text-lime underline">Go home</Link>
    </section>
  );
}