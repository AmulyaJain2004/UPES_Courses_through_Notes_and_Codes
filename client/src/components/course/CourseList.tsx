import { Link } from "react-router-dom";

import type { Course } from "../../content/types";
import { formatFileCount } from "../../utils/format";
import { NeedsNotesBadge } from "../ui/Badges";
import { Icon } from "../ui/Icon";

function CourseRow({ course }: { course: Course }) {
  return (
    <li>
      <Link
        to={course.route}
        className="flex min-h-14 items-center justify-between gap-3 px-4 py-3 hover:bg-surface-muted"
      >
        <span className="font-medium">{course.title}</span>
        <span className="flex shrink-0 items-center gap-2 text-sm text-ink-muted">
          {course.needsContent ? <NeedsNotesBadge /> : formatFileCount(course.fileCount)}
          <Icon name="chevronRight" size={16} className="opacity-60" />
        </span>
      </Link>
    </li>
  );
}

/** A bordered list of course rows, each linking to the course page. */
export function CourseList({ courses }: { courses: Course[] }) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-2xl border border-line bg-surface">
      {courses.map((course) => (
        <CourseRow key={course.route} course={course} />
      ))}
    </ul>
  );
}
