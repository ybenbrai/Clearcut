import Link from "next/link";

export default function NotFound() {
  return (
    <section className="mx-auto flex min-h-[50vh] max-w-xl flex-col items-center justify-center gap-4 text-center">
      <h1 className="text-3xl font-bold">This page is coming soon</h1>
      <p>It is not ready yet, but the background remover is.</p>
      <Link href="/" className="font-medium underline underline-offset-4">
        Remove a background
      </Link>
    </section>
  );
}
