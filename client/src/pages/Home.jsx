import { useDirectoryEntries } from "../hooks/useDirectoryEntries";
import { ErrorState, LoadingState } from "../components/StatusViews";
import SectionCard from "../components/repository/SectionCard";
import FolderNode from "../components/repository/FolderNode";

const ACADEMIC_YEAR_PATTERN = /^\d+(st|nd|rd|th)-year$/;
const ML_DL_TRAINING_FOLDER = "ML-DL-Intensive_Training";

function formatYearTitle(folderName) {
  return folderName.replace("-", " ").toUpperCase();
}

function Home() {
  const { entries: rootEntries, isLoading, errorMessage, reload } = useDirectoryEntries("");

  if (isLoading) {
    return <LoadingState message="Loading UPES Course Repository..." />;
  }

  if (errorMessage) {
    return <ErrorState message={errorMessage} onRetry={reload} />;
  }

  const academicYearEntries = rootEntries
    .filter((entry) => entry.type === "dir" && ACADEMIC_YEAR_PATTERN.test(entry.name))
    .sort((first, second) => first.name.localeCompare(second.name));
  const mlDlTrainingEntries = rootEntries.filter(
    (entry) => entry.type === "dir" && entry.name === ML_DL_TRAINING_FOLDER
  );

  return (
    <>
      <section className="hero">
        <div className="container">
          <h1 className="hero-title">
            UPES <span className="highlight">Course Repository</span>
          </h1>
          <p className="hero-subtitle">
            Access comprehensive notes, codes, and resources for all years
          </p>
        </div>
      </section>

      <main className="main-content">
        <div className="container">
          <section className="courses-section">
            <h2 className="section-title">📚 Academic Years</h2>
            <div className="courses-grid">
              {academicYearEntries.map((yearEntry) => (
                <SectionCard
                  key={yearEntry.path}
                  entry={yearEntry}
                  title={formatYearTitle(yearEntry.name)}
                />
              ))}
            </div>
          </section>

          {mlDlTrainingEntries.length > 0 && (
            <section className="training-section">
              <h2 className="section-title">🤖 ML/DL Intensive Training</h2>
              <div className="training-content">
                {mlDlTrainingEntries.map((entry) => (
                  <FolderNode key={entry.path} entry={entry} />
                ))}
              </div>
            </section>
          )}
        </div>
      </main>
    </>
  );
}

export default Home;
