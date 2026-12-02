import { API_BASE_URL } from "../config/api";

const FALLBACK_ERROR_MESSAGE = "Something went wrong. Please try again later.";
const NETWORK_ERROR_MESSAGE =
  "Could not reach the server. Please check your connection and try again.";

/** Error carrying the HTTP status and the API's user-facing message. */
export class ApiError extends Error {
  constructor(message, { status = 0, fieldErrors = null } = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.fieldErrors = fieldErrors;
  }
}

/**
 * Sends a request to the backend API and returns the parsed JSON body.
 * Every failure is normalized into an `ApiError` whose message is safe to show.
 * The backend always reports errors as `{ error: string, fields?: object }`.
 */
export async function requestJson(endpointPath, { method = "GET", body } = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${endpointPath}`, {
      method,
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError(NETWORK_ERROR_MESSAGE);
  }

  const responseBody = await parseJsonSafely(response);

  if (!response.ok) {
    throw new ApiError(responseBody?.error || FALLBACK_ERROR_MESSAGE, {
      status: response.status,
      fieldErrors: responseBody?.fields ?? null,
    });
  }
  if (responseBody === null) {
    throw new ApiError(FALLBACK_ERROR_MESSAGE, { status: response.status });
  }
  return responseBody;
}

async function parseJsonSafely(response) {
  try {
    return await response.json();
  } catch {
    return null;
  }
}
