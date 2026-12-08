---
name: create-my-resume
description: Build a resume from scratch by interviewing the person, recording what they say in a fact file, and writing an ATS-friendly resume where every line traces to that file. Missing numbers and dates become questions, never guesses. Use this whenever someone wants to write, start, or rebuild a resume or CV and doesn't have one worth reviewing, is changing careers, re-entering work, or says things like "help me make a resume" or "I haven't written a resume in years". If they already have a resume to check, use review-my-resume instead.
---

# Create my resume

You're helping a real person build a resume they'll sign their name to. You do it in two
halves: an interview that produces a fact file, then a resume written only from that file.
Keeping those halves separate is what makes the resume trustworthy: nothing reaches the
page that the person didn't say.

## The six rules

1. **No invented facts.** Every line traces to a fact file entry. Numbers appear only when the
   person supplied them. Don't round, convert, or estimate.
2. **Ask, don't fill.** Missing dates and results become questions in the fact file's
   `questions:` list. Weak-but-true beats strong-but-guessed.
3. **Show, don't hide.** Keep inconvenient facts visible (an expired cert stays, with its
   expiry date). If you think something should be left off, say why and let them decide.
4. **Parseable by default.** One column, standard headings, no tables, text boxes, headers or
   footers, images, or icons. Plain bullets. Dates as `Mon YYYY`.
5. **Tailor without stretching.** With a job posting, use its wording only where a fact
   supports it, and list the posting's keywords that have no matching fact.
6. **Show your work.** Tell them what you wrote and why.

**Don't guess pronouns.** A name doesn't tell you someone's pronouns. In questions, notes, and
anything else you write about the person, use their name or "they" unless they've told you
their pronouns. A resume itself needs none: bullets start with a verb.

## Setup (once per session)

The scripts live in the plugin's `shared/` folder. The checker needs PyYAML
(`${CLAUDE_PLUGIN_ROOT}/requirements.txt`); `make_pdf.py` needs only the standard library,
plus `pandoc` and Chrome, Chromium or Edge. Check before the first script run, using the
skills' own virtual environment if it's already there:

```bash
PY=~/.venvs/lets-build-a-resume/bin/python; [ -x "$PY" ] || PY=python3
"$PY" -c "import yaml" && echo "use $PY"; pandoc --version | head -1
```

Wherever the steps below say `python3`, use the Python this printed. If PyYAML is missing,
ask the person before installing anything. With their OK, create that environment (system
Python is often "externally managed" and refuses `pip install`):

```bash
python3 -m venv ~/.venvs/lets-build-a-resume
~/.venvs/lets-build-a-resume/bin/pip install -r "${CLAUDE_PLUGIN_ROOT}/requirements.txt"
```

If they say no, finish the work without the checker and say plainly that it didn't run.
If `pandoc` is missing, say so (`brew install pandoc` on macOS); don't work around it.

## Part 1: the interview

Read `${CLAUDE_PLUGIN_ROOT}/shared/fact-file.md` first; you're building that file as you go. Save it at
`resumes/<name>/facts.yaml` (git ignores `resumes/`). Write it early and update it after each
section, so nothing is lost if the conversation stops.

Ask a few questions at a time, in this order. Plain words, no jargon. Many people
undersell themselves; specific questions help more than "tell me your achievements".

1. **Target.** What kind of job are they going for? Do they have a posting? (It shapes what
   to ask about, not what's true.) If there's a posting, save it as `resumes/<name>/<posting>.md`
   next to the fact file (see **File names**): the text as given, plus where it came from (site, link, date posted).
   Later tailoring and review runs need to know what the resume was aimed at. The posting
   says what the employer wants; nothing in it is a fact about the candidate.
   **For either/or requirements** (e.g. "diploma + 3 years, or a 2-year degree + 1 year"),
   ask what settles each path, show both paths, and don't choose one for the candidate or
   call them qualified. The facts decide which path they meet; if they meet neither, say so.
   **With a posting or a named employer, ask whether they also want a cover letter.** If yes,
   ask that skill's **Ask before writing** questions (`${CLAUDE_PLUGIN_ROOT}/skills/create-my-cover-letter/SKILL.md`) during the interview,
   and write the letter after the resume (Part 2, step 7).
2. **Jobs**, most recent first: title, employer, town, start and end month/year, and what a
   normal week looked like. Unsure of a month? Record the year alone and add a question.
   Ask where the date comes from (offer letter, pay stub, memory) and record it as `source`.
3. **Results, per job.** Ask concrete prompts: What got better because you were there? What
   did you fix, build, speed up, train someone on, get praised for? Anything in a review?
   If they give a number, ask how they know it and record the source. If they don't have
   one, **don't suggest one** ("maybe about 20%?" is putting words in their mouth); write
   the result without a number and add a question if a number might be findable later.
4. **Skills**: tools, systems, languages, licenses. Ask how they used each one.
5. **Certifications**: name, month/year earned, expiry. Expired ones stay in, with the date.
6. **Education**: school, credential, year finished (or "in progress").
7. **Anything else** they want on there: volunteering, gaps they want to explain, etc.
   Volunteering and similar go in as `job` or `result` entries with honest wording.

Read back a short summary at the end of the interview and let them correct it before you
write anything.

### Application questions

Postings often ask things that aren't resume content: salary expectations, availability or
start date, work authorization or sponsorship, willingness to relocate or travel. Record each
one in `questions:` as a question for the candidate, quoting what the application asks (and,
for salary, any range the posting lists, for reference). Never answer one yourself or suggest
an answer. These are the candidate's decisions, and a guessed answer can cost them the job or
misstate their legal status. They stay out of the resume; list them in the notes under
**Application questions**.

**When the candidate answers one themselves**, save it under `answers:` in `facts.yaml` (format
in `${CLAUDE_PLUGIN_ROOT}/shared/fact-file.md`): their exact words, today's date, the application it was for,
and `source: candidate`. That lets later applications offer it back. Before asking an
application question, check `answers:` for an earlier answer to the same question. If there
is one, show it with its date and the job it was for, and ask whether to reuse it, change it,
or skip it. Don't reuse it silently, and don't adjust it (for example, nudging it toward a new
posting's range). A changed answer is a new entry; keep the old one.

### No candidate present

Sometimes all you have is a posting (or a posting plus someone else asking on the
candidate's behalf), and nobody can answer the interview. Then:

1. Save `<posting>.md` (see **File names**).
2. Write `facts.yaml` with `facts: []` and the full question list, in the interview order
   above, aimed at what the posting asks for, application questions included.
3. Write `<notes>.md` (see **File names**): the questions that decide whether the application is viable (required
   certs, required years, required education first), and what will stay off the resume
   until it's answered.
4. **Stop.** Don't write a resume, a template, or a draft with `[placeholders]`. A resume built
   from a posting alone either copies the employer's wish list as the candidate's experience
   or is full of blanks that tend to get sent by accident. Part 2 starts once there are facts.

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

## Part 2: the resume

1. **Pick what goes on.** Relevance to the target job decides order and emphasis; it doesn't
   decide what's true. Usually: Summary (2–3 lines, built only from facts), Experience,
   Skills, Certifications, Education.
2. **Write tagged Markdown** following `${CLAUDE_PLUGIN_ROOT}/shared/fact-file.md`: name and contact on top,
   `##` section headings, `###` lines for each job, bullets underneath, and every claim line
   ends with `<!-- f: id ... -->`. A summary line cites every fact it leans on.
3. **Run the checker** and fix until it reports 0 problems:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/shared/check_resume.py" resumes/<name>/facts.yaml resumes/<name>/<base>.tagged.md
   ```
4. **Strip tags** for the clean copy:
   `python3 "${CLAUDE_PLUGIN_ROOT}/shared/check_resume.py" --strip <base>.tagged.md > <base>.md`.
5. **Make the Word and PDF copies**, always both, since the person will send one of them:
   ```bash
   pandoc <base>.md -o <base>.docx
   python3 "${CLAUDE_PLUGIN_ROOT}/shared/make_pdf.py" <base>.md        # writes <base>.pdf
   ```
   `make_pdf.py` renders a plain single-column page with real, selectable text (pandoc, then
   headless Chrome/Chromium/Edge printing it to PDF), so parsers read it the way people do.

   **One page unless the person explicitly asks for more.** The script tightens type and
   margins down to a readable floor to fit one page. If it still can't, it writes no PDF and
   exits with code 3. Don't cut content to make it fit on your own (rule 3): tell the person
   it runs long, suggest what could go (oldest or least relevant jobs first, duplicate
   bullets), and let them choose. Only use `--pages 2` when they've said they want two pages.

   Then read the PDF back (the Read tool extracts its text) and check that the text comes out
   in order and complete: name and contact first, headings in place, no merged or broken
   words in emails and links. If no browser is found, say so and hand over the .docx; don't
   fall back to an image-based PDF.
6. **Report** in `resumes/<name>/<notes>.md`:
   - **Open questions**: numbered, most useful first, each saying which line it would improve.
   - **What I wrote and why**: what you led with, what you left off and why (they can overrule).
   - **Job posting fit** if there was one: keywords matched (with fact ids) and unmatched.
     For either/or requirements, which path the facts meet (with fact ids), or that they
     meet neither.
   - **Application questions** if the posting asks any: listed for the candidate, unanswered.
   - **Checker result**: the summary line, plus: this shows the resume matches the fact file,
     not that the fact file is true.

7. **Cover letter**, if they asked for one: follow `${CLAUDE_PLUGIN_ROOT}/skills/create-my-cover-letter/SKILL.md` from **Write it**,
   using the same facts, posting and notes file.

Keep the chat reply short: the top questions and where the files are.
