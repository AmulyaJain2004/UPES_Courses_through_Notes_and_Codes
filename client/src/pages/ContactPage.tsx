import { useState, type ChangeEvent, type FormEvent } from "react";

import { useDocumentTitle } from "../hooks/useDocumentTitle";
import { submitContactForm, type ContactSubmission } from "../services/contactService";

const EMPTY_CONTACT_SUBMISSION: ContactSubmission = { name: "", email: "", subject: "", message: "", website: "" };

type SubmissionStatus =
  | { state: "idle" }
  | { state: "sending" }
  | { state: "sent"; message: string }
  | { state: "failed"; message: string };

const FIELD_CLASS =
  "w-full rounded-xl border border-line-strong bg-surface px-3.5 py-3 text-base outline-none focus:border-accent disabled:opacity-60";

export function ContactPage() {
  useDocumentTitle("Contact");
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
    <div className="flex max-w-xl flex-col gap-6">
      <header className="flex flex-col gap-2">
        <h1 className="text-3xl font-bold tracking-tight">Contact</h1>
        <p className="text-ink-muted">
          Found a mistake, want a subject added, or have material to share? Send a message and you'll get a reply by email.
        </p>
      </header>

      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        {/* Honeypot: hidden from people and screen readers; bots fill it in. */}
        <div aria-hidden="true" className="absolute -left-[10000px] size-px overflow-hidden">
          <label htmlFor="website">Leave this field empty</label>
          <input id="website" name="website" type="text" tabIndex={-1} autoComplete="off" value={contactSubmission.website} onChange={updateField} />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <label className="flex flex-col gap-1.5 text-sm font-medium">
            Name
            <input name="name" required maxLength={100} autoComplete="name" value={contactSubmission.name} onChange={updateField} disabled={isSending} className={FIELD_CLASS} />
          </label>
          <label className="flex flex-col gap-1.5 text-sm font-medium">
            Email
            <input name="email" type="email" required maxLength={254} autoComplete="email" value={contactSubmission.email} onChange={updateField} disabled={isSending} className={FIELD_CLASS} />
          </label>
        </div>
        <label className="flex flex-col gap-1.5 text-sm font-medium">
          Subject
          <input name="subject" required maxLength={150} value={contactSubmission.subject} onChange={updateField} disabled={isSending} className={FIELD_CLASS} />
        </label>
        <label className="flex flex-col gap-1.5 text-sm font-medium">
          Message
          <textarea name="message" required maxLength={5000} rows={6} value={contactSubmission.message} onChange={updateField} disabled={isSending} className={FIELD_CLASS} />
        </label>

        <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
          <button type="submit" disabled={isSending} className="inline-flex min-h-11 items-center justify-center rounded-xl bg-accent px-5 font-semibold text-on-accent hover:opacity-90 disabled:opacity-60">
            {isSending ? "Sending…" : "Send message"}
          </button>
          {isSending && <p className="text-sm text-ink-muted">The server may take up to a minute to wake up.</p>}
        </div>

        <div aria-live="polite">
          {submissionStatus.state === "sent" && (
            <p className="rounded-xl bg-emerald-100 px-4 py-3 text-sm text-emerald-900 dark:bg-emerald-400/15 dark:text-emerald-200">{submissionStatus.message}</p>
          )}
          {submissionStatus.state === "failed" && (
            <p className="rounded-xl bg-rose-100 px-4 py-3 text-sm text-rose-900 dark:bg-rose-400/15 dark:text-rose-200">{submissionStatus.message}</p>
          )}
        </div>
      </form>
    </div>
  );
}
