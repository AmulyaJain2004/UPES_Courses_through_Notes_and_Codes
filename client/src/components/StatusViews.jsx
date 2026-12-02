export function LoadingState({ message }) {
  return (
    <div className="loading-container">
      <div className="loader"></div>
      <p>{message}</p>
    </div>
  );
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="error-container">
      <h2>⚠️ Error</h2>
      <p>{message}</p>
      {onRetry && (
        <button type="button" onClick={onRetry} className="retry-button">
          Retry
        </button>
      )}
    </div>
  );
}
