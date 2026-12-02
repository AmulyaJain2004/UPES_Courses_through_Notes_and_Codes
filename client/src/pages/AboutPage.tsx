import { CONTRIBUTING_URL, REPOSITORY_URL } from "../config/repository";
import { useDocumentTitle } from "../hooks/useDocumentTitle";

const CONTRIBUTION_STEPS = [
  { title: "Fork the repository", description: "Make your own copy of the repository on GitHub." },
  { title: "Add your material", description: "Put notes, lab code or past papers in the subject's folder." },
  { title: "Open a pull request", description: "It gets reviewed and goes live on this site automatically." },
] as const;

export function AboutPage() {
  useDocumentTitle("About");

  return (
    <article className="flex max-w-2xl flex-col gap-8">
      <header className="flex flex-col gap-3">
        <h1 className="text-3xl font-bold tracking-tight">About UPES Notes</h1>
        <p className="text-lg text-ink-muted">
          A free, open collection of notes, lab code and slides for UPES B.Tech CSE — written and shared by students, for
          students.
        </p>
      </header>

      <section className="flex flex-col gap-2">
        <h2 className="text-xl font-semibold">Why it exists</h2>
        <p className="leading-relaxed text-ink-muted">
          Good material is scattered across WhatsApp groups, drives and seniors' laptops. This site puts it in one place,
          organised by year, semester and subject, so anyone can find what they need in a few taps — on any phone.
        </p>
      </section>

      <section className="flex flex-col gap-4">
        <h2 className="text-xl font-semibold">Contribute in three steps</h2>
        <ol className="flex flex-col gap-3">
          {CONTRIBUTION_STEPS.map((step, index) => (
            <li key={step.title} className="flex gap-4 rounded-2xl border border-line bg-surface p-4">
              <span className="flex size-8 shrink-0 items-center justify-center rounded-full bg-accent-soft font-semibold text-accent-ink">
                {index + 1}
              </span>
              <span className="flex flex-col gap-0.5">
                <span className="font-semibold">{step.title}</span>
                <span className="text-sm text-ink-muted">{step.description}</span>
              </span>
            </li>
          ))}
        </ol>
        <div className="flex flex-wrap gap-3">
          <a href={CONTRIBUTING_URL} target="_blank" rel="noopener noreferrer" className="inline-flex min-h-11 items-center rounded-xl bg-accent px-4 font-semibold text-on-accent hover:opacity-90">
            Read the contributing guide
          </a>
          <a href={REPOSITORY_URL} target="_blank" rel="noopener noreferrer" className="inline-flex min-h-11 items-center rounded-xl border border-line bg-surface px-4 font-semibold hover:bg-surface-muted">
            View on GitHub
          </a>
        </div>
      </section>

      <section className="flex flex-col gap-2">
        <h2 className="text-xl font-semibold">License</h2>
        <p className="leading-relaxed text-ink-muted">
          Code is MIT licensed and original notes are CC BY-SA 4.0. Faculty slides, the syllabus and other third-party
          files belong to their authors and are shared for study only. This is a student project and is not affiliated
          with or endorsed by UPES.
        </p>
      </section>
    </article>
  );
}
