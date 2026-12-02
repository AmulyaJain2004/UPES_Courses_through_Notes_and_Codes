import { useState, type ChangeEvent, type FormEvent } from "react";

import { ACCENT_BUTTON } from "../components/ui/Buttons";
import { ISSUES_URL } from "../config/repository";
import { useDocumentHead } from "../seo/documentHead";
import { submitContactForm, type ContactSubmission } from "../services/contactService";

const EMPTY_CONTACT_SUBMISSION: ContactSubmission = { name: "", email: "", subject: "", message: "", website: "" };

type SubmissionStatus =
  | { state: "idle" }
  | { state: "sending" }
  | { state: "sent"; message: string }
  | { state: "failed"; message: string };

const FIELD_CLASS =
  "w-full border border-line-strong bg-surface px-3.5 py-3 text-[15px] outline-none focus:border-accent disabled:opacity-60";
const LABEL_CLASS = "flex flex-col gap-1.5 text-xs uppercase tracking-wider text-ink-muted";

export function ContactPage() {
  useDocumentHead({ title: "Contact", description: "Report a mistake, request a subject or share material for UPES Courses through Notes and Codes." });
  const [contactSubmission, setContactSubmission] = useState(EMPTY_CONTACT_SUBMISSION);
  const [submissionStatus, setSubmissionStatus] = useState<SubmissionStatus>({ state: "idle" });
  const isSending = submissionStatus.state === "sending";

  const updateField = (event: ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = event.target;
    setContactSubmission((previous) => ({ ...previous, [name]: value }));
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSubmissionStatus({ state: "sending" });
    try {
      const response = await submitContactForm(contactSubmission);
      setSubmissionStatus({ state: "sent", message: response.message });
      setContactSubmission(EMPTY_CONTACT_SUBMISSION);
    } catch (error) {
      setSubmissionStatus({ state: "failed", message: error instanceof Error ? error.message : String(error) });
    }
  };

  return (
    <div className="flex flex-col gap-10">
      <header className="-mx-4 -mt-6 flex flex-col gap-3 bg-hero px-5 py-8 sm:mx-0 sm:mt-0 sm:px-10 sm:py-10">
        <p className="text-xs uppercase tracking-[0.2em] opacity-75">Get in touch</p>
        <h1 className="text-3xl font-bold">Contact</h1>
        <p className="max-w-2xl text-base leading-relaxed opacity-85">
          Found a mistake, want a subject added, or have material to share? Send a message and you'll get a reply by email.
        </p>
      </header>

      <form onSubmit={handleSubmit} className="flex max-w-xl flex-col gap-5">
        <noscript>
          <p className="border border-accent bg-accent-soft px-4 py-3">
            Sending this form needs JavaScript. You can also{" "}
            <a href={ISSUES_URL} className="font-semibold underline">open an issue on GitHub</a>.
          </p>
        </noscript>

        {/* Honeypot: hidden from people and screen readers; bots fill it in. */}
        <div aria-hidden="true" className="absolute -left-[10000px] size-px overflow-hidden">
          <label htmlFor="website">Leave this field empty</label>
          <input id="website" name="website" type="text" tabIndex={-1} autoComplete="off" value={contactSubmission.website} onChange={updateField} />
        </div>

        <div className="grid gap-5 sm:grid-cols-2">
          <label className={LABEL_CLASS}>
            Name
            <input name="name" required maxLength={100} autoComplete="name" value={contactSubmission.name} onChange={updateField} disabled={isSending} className={`${FIELD_CLASS} normal-case tracking-normal text-ink`} />
          </label>
          <label className={LABEL_CLASS}>
            Email
            <input name="email" type="email" required maxLength={254} autoComplete="email" value={contactSubmission.email} onChange={updateField} disabled={isSending} className={`${FIELD_CLASS} normal-case tracking-normal text-ink`} />
          </label>
        </div>
        <label className={LABEL_CLASS}>
          Subject
          <input name="subject" required maxLength={150} value={contactSubmission.subject} onChange={updateField} disabled={isSending} className={`${FIELD_CLASS} normal-case tracking-normal text-ink`} />
        </label>
        <label className={LABEL_CLASS}>
          Message
          <textarea name="message" required maxLength={5000} rows={6} value={contactSubmission.message} onChange={updateField} disabled={isSending} className={`${FIELD_CLASS} normal-case tracking-normal text-ink`} />
        </label>

        <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
          <button type="submit" disabled={isSending} className={ACCENT_BUTTON}>
            {isSending ? "Sending…" : "Send message"}
          </button>
          {isSending && <p className="text-ink-muted">The server may take up to a minute to wake up.</p>}
        </div>

        <div aria-live="polite">
          {submissionStatus.state === "sent" && (
            <p className="border border-line bg-surface-muted px-4 py-3">{submissionStatus.message}</p>
          )}
          {submissionStatus.state === "failed" && (
            <p className="border border-accent bg-accent-soft px-4 py-3 text-ink">
              <strong className="font-semibold">Not sent.</strong> {submissionStatus.message}
            </p>
          )}
        </div>
      </form>
    </div>
  );
}
