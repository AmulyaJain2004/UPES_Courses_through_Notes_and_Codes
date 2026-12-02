import { useEffect, useState } from "react";

export type RemoteText =
  | { status: "loading" }
  | { status: "loaded"; text: string }
  | { status: "failed"; message: string };

/** Fetches a text file. The state is derived per URL, so switching files never shows stale text. */
export function useRemoteText(url: string): RemoteText {
  const [result, setResult] = useState<{ url: string; value: RemoteText } | null>(null);

  useEffect(() => {
    let isCancelled = false;
    fetch(url)
      .then((response) => {
        if (!response.ok) throw new Error(`The file could not be loaded (HTTP ${response.status}).`);
        return response.text();
      })
      .then((text) => {
        if (!isCancelled) setResult({ url, value: { status: "loaded", text } });
      })
      .catch((error: unknown) => {
        const message = error instanceof Error ? error.message : "The file could not be loaded.";
        if (!isCancelled) setResult({ url, value: { status: "failed", message } });
      });
    return () => {
      isCancelled = true;
    };
  }, [url]);

  return result?.url === url ? result.value : { status: "loading" };
}
