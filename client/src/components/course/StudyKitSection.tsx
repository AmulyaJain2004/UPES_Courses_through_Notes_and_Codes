import type { ReactNode } from "react";

import { CONTRIBUTING_URL } from "../../config/repository";
import { repositoryUrls } from "../../content/repositoryUrls";
import { buildStudyPrompt, studyPromptFileName } from "../../content/studyPrompt";
import type { Course, RepositoryFile } from "../../content/types";
import { ACCENT_BUTTON, OUTLINE_BUTTON } from "../ui/Buttons";
import { CopyButton } from "../ui/CopyButton";
import { RepositoryFileLink } from "./RepositoryFileLink";

const CARD = "flex flex-col gap-3 border border-line bg-surface-gradient p-5";
const CARD_LABEL = "text-xs uppercase tracking-[0.2em] text-ink-muted";

function StudyKitCard({ label, title, children }: { label: string; title: string; children: ReactNode }) {
  return (
    <div className={CARD}>
      <p className={CARD_LABEL}>{label}</p>
      <h3 className="text-lg font-bold">{title}</h3>
      {children}
    </div>
  );
}

function MissingMaterial({ description }: { description: string }) {
  return (
    <>
      <p className="text-ink-muted">{description}</p>
      <a href={CONTRIBUTING_URL} target="_blank" rel="noopener noreferrer" className={`${OUTLINE_BUTTON} self-start`}>
        Add it on GitHub
      </a>
    </>
  );
}

function NotesCard({ notes }: { notes: RepositoryFile | null }) {
  return (
    <StudyKitCard label="01 · Notes" title="AI study notes">
      {notes ? (
        <>
          <p className="text-ink-muted">Unit-wise notes for the whole syllabus. AI-generated: check them against your class notes.</p>
          <RepositoryFileLink file={notes} className={`${ACCENT_BUTTON} self-start`}>
            Read the notes
          </RepositoryFileLink>
        </>
      ) : (
        <MissingMaterial description="Not written yet. Generate them with the study prompt and add them for everyone." />
      )}
    </StudyKitCard>
  );
}

function StudyPromptCard({ course }: { course: Course }) {
  const customPrompt = course.studyKit.customPrompt;
  if (customPrompt) {
    return (
      <StudyKitCard label="02 · Prompt" title="Study prompt">
        <p className="text-ink-muted">A prompt written for this subject. Paste it into any AI chat to get a personal tutor.</p>
        <div className="flex flex-wrap gap-2">
          <RepositoryFileLink file={customPrompt} className={ACCENT_BUTTON}>Open the prompt</RepositoryFileLink>
          <a href={repositoryUrls.download(customPrompt.path)} target="_blank" rel="noopener noreferrer" className={OUTLINE_BUTTON}>
            Download
          </a>
        </div>
      </StudyKitCard>
    );
  }

  const prompt = buildStudyPrompt(course);
  return (
    <StudyKitCard label="02 · Prompt" title="Study prompt">
      <p className="text-ink-muted">
        Paste into ChatGPT, Claude or Gemini to get a tutor that teaches this subject unit by unit and tests you like an
        examiner.
      </p>
      <div className="flex flex-wrap gap-2">
        <CopyButton text={prompt} label="Copy prompt" />
        <a
          href={`data:text/markdown;charset=utf-8,${encodeURIComponent(prompt)}`}
          download={studyPromptFileName(course)}
          className={OUTLINE_BUTTON}
        >
          Download .md
        </a>
      </div>
      <details className="group/prompt border-t border-line pt-3">
        <summary className="cursor-pointer text-sm text-ink-muted hover:text-ink">Show the prompt</summary>
        <pre className="mt-3 max-h-96 overflow-auto whitespace-pre-wrap bg-surface-muted p-4 text-[13px] leading-relaxed">{prompt}</pre>
      </details>
    </StudyKitCard>
  );
}

function HandwrittenNotesCard({ links }: { links: RepositoryFile | null }) {
  return (
    <StudyKitCard label="03 · Handwritten" title="Handwritten notes">
      {links ? (
        <>
          <p className="text-ink-muted">Hand-picked handwritten notes from around the web, by unit.</p>
          <RepositoryFileLink file={links} className={`${ACCENT_BUTTON} self-start`}>
            See the links
          </RepositoryFileLink>
        </>
      ) : (
        <MissingMaterial description="No links yet. Know good handwritten notes for this subject? Share the link." />
      )}
    </StudyKitCard>
  );
}

/** Curated material for a subject: AI notes, a study prompt and handwritten-notes links. */
export function StudyKitSection({ course }: { course: Course }) {
  return (
    <section aria-labelledby="study-kit-title" className="flex flex-col gap-3">
      <div className="flex items-baseline justify-between border-b border-line pb-2">
        <h2 id="study-kit-title" className="text-xl font-bold">Study kit</h2>
        <span className="text-xs text-ink-muted">Start here</span>
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <NotesCard notes={course.studyKit.notes} />
        <StudyPromptCard course={course} />
        <HandwrittenNotesCard links={course.studyKit.links} />
      </div>
    </section>
  );
}
