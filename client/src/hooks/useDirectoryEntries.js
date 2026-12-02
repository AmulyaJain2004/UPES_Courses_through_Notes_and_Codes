import { useCallback, useEffect, useState } from "react";
import { fetchDirectoryEntries } from "../services/repositoryContentsService";

const EMPTY_RESULT = { requestKey: null, entries: [], errorMessage: null };

/**
 * Loads the entries of one repository folder.
 * Pass `isEnabled: false` to defer loading (e.g. until a folder is expanded).
 *
 * Loading state is derived, not stored: the hook is loading whenever the
 * latest result belongs to a different request than the current one.
 */
export function useDirectoryEntries(directoryPath, { isEnabled = true } = {}) {
  const [reloadCount, setReloadCount] = useState(0);
  const [result, setResult] = useState(EMPTY_RESULT);
  const requestKey = `${directoryPath}#${reloadCount}`;

  useEffect(() => {
    if (!isEnabled) return undefined;

    let isCancelled = false;
    fetchDirectoryEntries(directoryPath)
      .then((entries) => {
        if (!isCancelled) setResult({ requestKey, entries, errorMessage: null });
      })
      .catch((error) => {
        if (!isCancelled) setResult({ requestKey, entries: [], errorMessage: error.message });
      });

    return () => {
      isCancelled = true;
    };
  }, [directoryPath, isEnabled, requestKey]);

  const reload = useCallback(() => setReloadCount((count) => count + 1), []);
  const isCurrentResult = result.requestKey === requestKey;

  return {
    entries: isCurrentResult ? result.entries : [],
    errorMessage: isCurrentResult ? result.errorMessage : null,
    isLoading: isEnabled && !isCurrentResult,
    reload,
  };
}
