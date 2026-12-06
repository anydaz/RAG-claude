import Link from "next/link";
import ThemeToggle from "@/components/ThemeToggle";

export type LegalSection = {
  heading: string;
  body: string;
};

type LegalPageProps = {
  title: string;
  updated: string;
  sections: LegalSection[];
};

export default function LegalPage({ title, updated, sections }: LegalPageProps) {
  return (
    <div className="min-h-screen bg-[#f0f4f9] dark:bg-[#131314]">
      <header className="flex items-center justify-between px-6 py-3">
        <Link
          href="/"
          className="text-lg font-medium text-slate-800 dark:text-slate-100 tracking-tight hover:opacity-80"
        >
          ← Back
        </Link>
        <ThemeToggle />
      </header>

      <main className="mx-auto max-w-2xl px-6 pb-16 pt-4">
        <h1 className="text-2xl font-semibold text-slate-800 dark:text-slate-100">{title}</h1>
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">Last updated {updated}</p>

        {sections.map((section) => (
          <section key={section.heading} className="mt-8">
            <h2 className="text-lg font-medium text-slate-800 dark:text-slate-100">
              {section.heading}
            </h2>
            <p className="mt-2 text-sm leading-relaxed text-slate-700 dark:text-slate-300">
              {section.body}
            </p>
          </section>
        ))}
      </main>
    </div>
  );
}
