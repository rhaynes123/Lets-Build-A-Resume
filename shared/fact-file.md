# The fact file

One YAML file per person. Every claim on the resume must trace back to an entry here.
Real fact files live in `resumes/` and never get committed.

## File names

Every resume file uses one base name, built from the person's name as they write it:

- `First-Last-Resume` normally, e.g. `Jordan-Rivera-Resume`
- `First-Last-Resume-Employer` when tailored to a posting, e.g.
  `Jordan-Rivera-Resume-Meridian-Health-Clinics`. Use the employer's short name, dropping
  "Inc", "LLC" and the like. Tailored versions for different employers then sit side by side
  instead of overwriting each other.

Words are joined with hyphens, using letters and digits only (drop apostrophes, accents
become plain letters). Below, `<base>` means that name. The four files are:

- `<base>.tagged.md`: the working copy with fact tags, the one the checker reads
- `<base>.md`: tags stripped
- `<base>.docx` and `<base>.pdf`: the copies the person sends; the file name is what a
  recruiter sees, which is why it carries the person's name

The notes follow the same pattern with `Notes` in place of `Resume`: `First-Last-Notes.md`, or
`First-Last-Notes-Employer.md` for a tailored version, so each version keeps its own notes.
Below, `<notes>` means that name. If the person's name isn't known yet, use `Candidate` in
place of `First-Last` (e.g. `Candidate-Notes-Central-City-Health.md`) and rename once it is.

A saved job posting is named the same way: `First-Last-Posting-Employer.md` (e.g.
`Jordan-Rivera-Posting-Meridian-Health-Clinics.md`), so each application keeps the posting it
was aimed at. Below, `<posting>` means that name. `facts.yaml` stays a single file: every
application draws on the same facts.

A cover letter uses `Cover-Letter` in place of `Resume`, e.g.
`Jordan-Rivera-Cover-Letter-Meridian-Health-Clinics.pdf`, with the same four files, and
shares the notes file of the resume for that posting.

## What the checker proves (and what it doesn't)

`check_resume.py` proves the resume is **consistent with the fact file**: every bullet cites
entries that exist, every number on a line appears in the entries it cites, and every date
matches. It does **not** prove the fact file is true. If the fact file says you ran a team of
400, the checker will happily approve "Led a team of 400". The `source` field exists so a
human can judge how much to trust each entry.

## Shape

```yaml
facts:
  - id: job-northwind            # unique, lowercase-with-hyphens; resume lines cite this
    kind: job                    # job | result | skill | cert | school
    fact: "Support analyst at Northwind Traders, Columbus OH. Handled tier-2 tickets."
    start: 2019-03               # YYYY or YYYY-MM (quote it if YAML gets clever: "2019-03")
    end: 2022-08                 # omit, or null, while the job is current
    source: offer letter         # how the person knows: review, pay stub, memory, offer letter...

  - id: res-ticket-backlog
    kind: result
    fact: "Cut the open ticket backlog from 240 to 60 in six months."
    date: 2021
    source: 2021 performance review

  - id: cert-ccna
    kind: cert
    fact: "Cisco CCNA"
    date: 2018-05                # earned
    expires: 2021-05             # keep it even when it's past; the resume shows it, it doesn't hide it
    source: Cisco certificate PDF

questions:                       # gaps found while interviewing or reviewing; never fill them by guessing
  - about: job-northwind         # optional: the fact id this question is about
    ask: "What month did you leave Northwind?"

answers:                         # the candidate's own answers to application questions; never on the resume
  - id: ans-salary-2026-11       # unique across facts and answers
    question: "Salary expectations"            # what the application asked
    answer: "$62,000 to $68,000, open to discussing"   # exactly what the candidate said
    date: 2026-11-20             # when they gave it (YYYY-MM-DD)
    for: "IT Operations Manager, Meridian Health Clinics"   # optional: the application it was for
    source: candidate            # required, and always "candidate"
```

### Application answers

Applications ask things that aren't resume content: salary expectations, availability,
work authorization. When the candidate answers one themselves, record it under `answers:` so
it can be offered back to them on later applications. Rules:

- **Only the candidate's own answer.** `source` must be `candidate`. Never record a number or
  answer that Claude suggested, inferred from a posting's range, or "rounded" for them.
- **Dated.** Salary expectations go stale; the date lets them judge whether it still holds.
- **Offered back, not filled in.** On a later application, show the previous answer with its
  date and the job it was for, and ask whether to reuse it, change it, or skip it. If they
  change it, add a new entry; keep the old one as history.
- **Never on the resume.** Answers sit outside `facts:` so a resume line can't cite them.
  A cover letter may cite one (usually "why do you want this job"), but only with the
  candidate's OK for that letter, and salary only when the posting asks for it in the letter.

### Field rules

| field     | required | notes |
|-----------|----------|-------|
| `id`      | yes      | unique across the file |
| `kind`    | yes      | `job`, `result`, `skill`, `cert`, `school` |
| `fact`    | yes      | the person's own words; numbers here are the only numbers the resume may use |
| `source`  | yes      | how they know it; `memory` is allowed, it just tells the reader to double-check |
| `start`, `end` | no  | jobs and schools |
| `date`, `expires` | no | results and certs |

Results usually belong to a job: put the job's id in the result's `fact` text or keep them
adjacent; the checker doesn't need a link field, the resume line cites both ids.

## Tagging the resume

The working resume is Markdown. Each line that makes a claim ends with an HTML comment naming
the fact ids it used:

```markdown
## Experience

**Support Analyst**, Northwind Traders · Mar 2019 – Aug 2022 <!-- f: job-northwind -->

- Cut the open ticket backlog from 240 to 60 in six months <!-- f: res-ticket-backlog -->
```

The tags don't show when the Markdown is rendered. Strip them before exporting to PDF/DOCX:
`python shared/check_resume.py --strip First-Last-Resume.tagged.md > First-Last-Resume.md`.

Lines above the first `##` heading (name, contact details) are not checked.

## Tagging a cover letter

Same tags, checked with `check_resume.py --letter`. Everything above the `Dear ...` line
(contact details, date, address) is unchecked. From the salutation on, each paragraph is one
line ending in a tag. A paragraph may cite answers as well as facts. A paragraph that claims
nothing about the candidate ("Thank you for your time.") is tagged `none`:

```markdown
Dear Hiring Manager,

At Contoso Pharmacy I manage a team of 4 and the network for 31 locations. <!-- f: job-contoso -->

Thank you for your time. <!-- f: none -->

Sincerely,
```

Untagged lines of up to 4 words (salutation, sign-off, name) are fine.

## What the checker flags

1. A bullet with no `<!-- f: ... -->` tag.
2. A tag citing an id that isn't in the fact file.
3. A number on the line that doesn't appear in any cited entry's `fact` or dates.
4. A date on the line (`Mar 2019`, `2019-03`, `2019`) that doesn't match a cited entry's dates,
   or a line saying "Present" when a cited job has an `end` date.
5. An untagged line below the first heading that contains a number.
6. Fact file problems: duplicate ids, unknown kinds, missing `fact` or `source`.
7. A resume line citing an application answer, and answers that aren't marked
   `source: candidate` or lack a `YYYY-MM-DD` date.
8. In a letter: an untagged line over 4 words, and a `none` line with a number in it.
9. No `## ` heading in a resume, or no `Dear` line in a letter, since then nothing below
   the header would be checked.

Open `questions` are listed as a reminder, not as errors.
