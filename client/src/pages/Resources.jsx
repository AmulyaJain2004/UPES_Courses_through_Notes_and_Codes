import { useDirectoryEntries } from "../hooks/useDirectoryEntries";
import { ErrorState, LoadingState } from "../components/StatusViews";
import SectionCard from "../components/repository/SectionCard";

const IMPORTANT_RESOURCES_FOLDER = "Important_Resources";

function formatCategoryTitle(folderName) {
  return folderName.replace(/_/g, " ").toUpperCase();
}

function Resources() {
  const {
    entries: resourceCategoryEntries,
    isLoading,
    errorMessage,
    reload,
  } = useDirectoryEntries(IMPORTANT_RESOURCES_FOLDER);

  if (isLoading) {
    return <LoadingState message="Loading Resources..." />;
  }

  if (errorMessage) {
    return <ErrorState message={errorMessage} onRetry={reload} />;
  }

  return (
    <>
      <section className="hero">
        <div className="container">
          <h1 className="hero-title">
            Important <span className="highlight">Resources</span>
          </h1>
          <p className="hero-subtitle">
            Essential materials and references for your studies
          </p>
        </div>
      </section>

      <main className="main-content">
        <div className="container">
          <section className="courses-section">
            <h2 className="section-title">📖 Resource Categories</h2>
            <div className="courses-grid">
              {resourceCategoryEntries
                .filter((entry) => entry.type === "dir")
                .map((categoryEntry) => (
                  <SectionCard
                    key={categoryEntry.path}
                    entry={categoryEntry}
                    title={formatCategoryTitle(categoryEntry.name)}
                  />
                ))}
            </div>
          </section>
        </div>
      </main>
    </>
  );
}

export default Resources;
