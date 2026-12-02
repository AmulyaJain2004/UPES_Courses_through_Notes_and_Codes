import { API_BASE_URL } from "../config/api";

const FALLBACK_ERROR_MESSAGE = "Something went wrong. Please try again later.";
const NETWORK_ERROR_MESSAGE = "Could not reach the server. Please check your connection and try again.";

type FieldErrors = Record<string, string[]>;

/** Error carrying the HTTP status and the API's user-facing message. */
export class ApiError extends Error {
  readonly status: number;
  readonly fieldErrors: FieldErrors | null;

  constructor(message: string, status = 0, fieldErrors: FieldErrors | null = null) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.fieldErrors = fieldErrors;
  }
}

interface ApiErrorBody {
  error?: string;
  fields?: FieldErrors;
}

/**
 * Sends a JSON request to the backend. Every failure becomes an `ApiError`
 * whose message is safe to show; the backend reports `{ error, fields? }`.
 */
export async function requestJson<TResponse>(
  endpointPath: string,
  { method = "GET", body }: { method?: "GET" | "POST"; body?: unknown } = {},
): Promise<TResponse> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${endpointPath}`, {
      method,
      headers: body === undefined ? undefined : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(NETWORK_ERROR_MESSAGE);
  }

  const responseBody: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const errorBody = (responseBody ?? {}) as ApiErrorBody;
    throw new ApiError(errorBody.error ?? FALLBACK_ERROR_MESSAGE, response.status, errorBody.fields ?? null);
  }
  if (responseBody === null) throw new ApiError(FALLBACK_ERROR_MESSAGE, response.status);
  return responseBody as TResponse;
}
