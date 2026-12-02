import { Icon } from "../ui/Icon";

interface SearchBoxProps {
  query: string;
  onQueryChange: (query: string) => void;
}

export function SearchBox({ query, onQueryChange }: SearchBoxProps) {
  return (
    <form role="search" onSubmit={(event) => event.preventDefault()}>
      <label htmlFor="site-search" className="sr-only">
        Search subjects and files
      </label>
      <div className="flex h-12 items-center gap-2.5 border border-line-strong bg-surface px-3.5 text-ink focus-within:border-accent">
        <Icon name="search" className="shrink-0 text-ink-muted" />
        <input
          id="site-search"
          type="search"
          value={query}
          onChange={(event) => onQueryChange(event.target.value)}
          placeholder="Search subjects, topics, files"
          autoComplete="off"
          enterKeyHint="search"
          className="h-full min-w-0 flex-1 bg-transparent text-[15px] outline-none placeholder:text-ink-muted"
        />
      </div>
      <noscript>
        <p className="mt-2 text-xs opacity-80">Search needs JavaScript. Every subject is listed by year below.</p>
      </noscript>
    </form>
  );
}
