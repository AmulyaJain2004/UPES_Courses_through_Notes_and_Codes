import { Link } from "react-router-dom";

import type { Course } from "../../content/types";
import { formatFileCount } from "../../utils/format";
import { NeedsNotesBadge } from "../ui/Badges";
import { Icon } from "../ui/Icon";

function CourseRow({ course }: { course: Course }) {
  return (
    <li>
      <Link to={course.route} className="flex min-h-14 items-center justify-between gap-3 px-4 py-3 hover:bg-surface-muted">
        <span className="text-[17px] font-semibold">{course.title}</span>
        <span className="flex shrink-0 items-center gap-2 font-mono text-xs text-ink-muted">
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
    <ul className="divide-y divide-line border border-line bg-surface-gradient">
      {courses.map((course) => (
        <CourseRow key={course.route} course={course} />
      ))}
    </ul>
  );
}
