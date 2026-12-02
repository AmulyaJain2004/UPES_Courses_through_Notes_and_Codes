# Notes-writing prompt

Use this to generate `Study_Kit/notes.md` for a subject, so every subject's notes
share the same structure. Replace the two placeholders, paste the whole prompt
into ChatGPT, Claude or Gemini, then **read and correct the output** before you
open a pull request.

---

You are writing exam-focused study notes for the course **[SUBJECT NAME]** in the
B.Tech Computer Science and Engineering program at UPES (University of Petroleum
and Energy Studies, Dehradun).

These are the official syllabus units for the course:

```
[PASTE THE SUBJECT'S UNITS FROM THE SYLLABUS PDF HERE]
```

Write the notes in Markdown with exactly this structure:

1. A level-1 heading with the course name.
2. For each unit, a level-2 heading "Unit N: <unit title>", then for each topic in
   that unit a level-3 heading, followed by:
   - a two or three sentence plain-language explanation,
   - the key definitions, formulas or algorithms (use tables when comparing things),
   - one short worked example (a numerical, a diagram described in words, or a
     short commented code snippet for programming topics),
   - a line starting with "**Exam tip:**" saying what is usually asked.
3. At the end of each unit, "**Quick revision**": 5 to 8 bullet points.
4. At the end of the document, "## Likely exam questions": 10 questions mixing
   2-mark, 5-mark and 10-mark styles, without answers.

Rules:
- Cover every unit and topic listed above, in that order, and nothing outside it.
- Be accurate. If a topic is ambiguous, state the standard textbook interpretation.
- Keep it concise: aim for one to two screens per topic.
- Do not use em dashes.
