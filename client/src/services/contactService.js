import { requestJson } from "./apiClient";

/**
 * Submits the contact form.
 * @param {{ name: string, email: string, subject: string, message: string, website?: string }} contactSubmission
 *   `website` is a honeypot field that real users leave empty.
 * @returns {Promise<{ success: boolean, message: string }>}
 */
export function submitContactForm(contactSubmission) {
  return requestJson("/contact/", { method: "POST", body: contactSubmission });
}
