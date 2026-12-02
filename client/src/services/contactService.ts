import { requestJson } from "./apiClient";

export interface ContactSubmission {
  name: string;
  email: string;
  subject: string;
  message: string;
  /** Honeypot: hidden from people, so only bots fill it in. */
  website: string;
}

interface ContactSubmissionResponse {
  success: boolean;
  message: string;
}

export function submitContactForm(contactSubmission: ContactSubmission): Promise<ContactSubmissionResponse> {
  return requestJson<ContactSubmissionResponse>("/contact/", { method: "POST", body: contactSubmission });
}
