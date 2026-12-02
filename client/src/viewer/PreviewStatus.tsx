export function PreviewLoading({ label = "Loading preview…" }: { label?: string }) {
  return <p className="px-5 py-10 text-center text-ink-muted" role="status">{label}</p>;
}

export function PreviewFailed({ message }: { message: string }) {
  return (
    <p className="border-t-[3px] border-accent px-5 py-8 text-center" role="alert">
      {message} Use the download or GitHub link above instead.
    </p>
  );
}
