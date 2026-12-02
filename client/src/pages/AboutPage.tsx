import { ACCENT_BUTTON, OUTLINE_BUTTON } from "../components/ui/Buttons";
import { CONTRIBUTING_URL, REPOSITORY_URL } from "../config/repository";
import { SITE_FULL_NAME } from "../config/site";
import { useDocumentHead } from "../seo/documentHead";

const CONTRIBUTION_STEPS = [
  { title: "Fork the repository", description: "Make your own copy of the repository on GitHub." },
  { title: "Add your material", description: "Put notes, lab code or past papers in the subject's folder." },
  { title: "Open a pull request", description: "It gets reviewed and goes live on this site automatically." },
] as const;

export function AboutPage() {
  useDocumentHead({ title: "About", description: "Why this open collection of UPES CSE notes exists and how to contribute your own." });

  return (
    <article className="flex flex-col gap-10">
      <header className="-mx-4 -mt-6 flex flex-col gap-3 bg-hero px-5 py-8 sm:mx-0 sm:mt-0 sm:px-10 sm:py-10">
        <p className="text-xs uppercase tracking-[0.2em] opacity-75">By students, for students</p>
        <h1 className="text-3xl font-bold">About {SITE_FULL_NAME}</h1>
        <p className="max-w-2xl text-base leading-relaxed opacity-85">
          A free, open collection of notes, lab code and slides for UPES B.Tech CSE, written and shared by the people who
          sat the same exams.
        </p>
      </header>

      <div className="flex max-w-2xl flex-col gap-10">
        <section className="flex flex-col gap-3">
          <h2 className="border-b border-line pb-2 text-xl font-bold">Why it exists</h2>
          <p className="text-base leading-relaxed text-ink-muted">
            Good material is scattered across WhatsApp groups, drives and seniors' laptops. This site puts it in one place,
            organised by year, semester and subject, so anyone can find what they need in a few taps on any phone.
          </p>
        </section>

        <section className="flex flex-col gap-4">
          <h2 className="border-b border-line pb-2 text-xl font-bold">Contribute in three steps</h2>
          <ol className="flex flex-col border border-line bg-surface-gradient">
            {CONTRIBUTION_STEPS.map((step, index) => (
              <li key={step.title} className="flex gap-4 border-t border-line p-4 first:border-t-0">
                <span className="text-sm font-semibold text-accent-ink">0{index + 1}</span>
                <span className="flex flex-col gap-0.5">
                  <span className="text-base font-bold">{step.title}</span>
                  <span className="text-ink-muted">{step.description}</span>
                </span>
              </li>
            ))}
          </ol>
          <div className="flex flex-wrap gap-3">
            <a href={CONTRIBUTING_URL} target="_blank" rel="noopener noreferrer" className={ACCENT_BUTTON}>
              Read the contributing guide
            </a>
            <a href={REPOSITORY_URL} target="_blank" rel="noopener noreferrer" className={OUTLINE_BUTTON}>
              View on GitHub
            </a>
          </div>
        </section>

        <section className="flex flex-col gap-3">
          <h2 className="border-b border-line pb-2 text-xl font-bold">License</h2>
          <p className="text-base leading-relaxed text-ink-muted">
            Code is MIT licensed and original notes are CC BY-SA 4.0. Faculty slides, the syllabus and other third-party
            files belong to their authors and are shared for study only. This is a student project and is not affiliated
            with or endorsed by UPES.
          </p>
        </section>
      </div>
    </article>
  );
}
