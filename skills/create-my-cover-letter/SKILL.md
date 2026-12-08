---
name: create-my-cover-letter
description: Write a cover letter for a specific job from the person's fact file and the job posting, where every sentence about them traces to a fact or to their own words. Reasons for wanting the job are asked, never invented. Use this whenever someone wants a cover letter, letter of interest, or application letter, or says "write me a cover letter for this job". create-my-resume and review-my-resume offer it too.
---

# Create my cover letter

A cover letter is the resume's claims in sentences, plus one thing a resume never says: why
this person wants this job. Both have to be true. The facts come from `facts.yaml`, and the
reasons come from the candidate.

## The rules

The six resume rules apply here too:

1. **No invented facts.** Every sentence about the candidate cites a fact or an answer.
2. **Ask, don't fill.** No made-up enthusiasm ("I've always admired..."), company research
   they didn't do, or soft skills they didn't show with an example.
3. **Show, don't hide.** Don't paper over a gap or a missing requirement with vague wording.
   If they want to address it, ask what they want to say.
4. **Parseable by default.** Plain paragraphs, no tables or columns, one page.
5. **Tailor without stretching.** Use the posting's words only where a fact backs them.
6. **Show your work.** Say which facts each paragraph uses and what you left out.

**Don't guess pronouns.** Use the person's name or "they" in notes and questions unless they've
told you their pronouns. The letter itself is in the first person.

## Setup (once per session)

```bash
PY=~/.venvs/lets-build-a-resume/bin/python; [ -x "$PY" ] || PY=python3
"$PY" -c "import yaml" && echo "use $PY"; pandoc --version | head -1
```

Use the printed Python wherever the steps say `python3`. If PyYAML is missing, ask before
installing. With their OK, run `python3 -m venv ~/.venvs/lets-build-a-resume` and then
`~/.venvs/lets-build-a-resume/bin/pip install -r "${CLAUDE_PLUGIN_ROOT}/requirements.txt"`.

## Inputs

- **`resumes/<name>/facts.yaml`.** Read `${CLAUDE_PLUGIN_ROOT}/shared/fact-file.md` first.
  If there's no fact file, run the create-my-resume interview to build one
  (`${CLAUDE_PLUGIN_ROOT}/skills/create-my-resume/SKILL.md`, Part 1). A letter needs the same
  facts a resume does.
- **The posting.** A letter is written to one employer. Use the saved `<posting>.md` if there
  is one. Otherwise save it there (see **File names**). With no posting and no employer, ask
  which job it's for, and stop until you know.

If nobody is there to answer (a posting alone), follow create-my-resume's **No candidate
present** steps, adding the questions below, and write no letter.

## Ask before writing

Check `answers:` first, and offer back an earlier answer with its date and the job it was for.
Ask only what's missing:

1. **Why this job, why this employer?** Record their words under `answers:` (question
   "Why do you want this job?", `for:` the posting, `source: candidate`, today's date). If
   they have no reason beyond needing work, the letter says nothing about motivation. That's
   better than inventing one.
2. **Which two or three things should the employer hear about first?** Offer the facts that
   match the posting best, and let them choose.
3. **Anything the posting asks the letter to cover** (salary requirements, start date,
   relocation)? Those are application questions. Offer an earlier answer back, or ask, and
   never suggest one.
4. **Who it's addressed to.** A name only if they give one, otherwise "Dear Hiring Manager".

## Write it

1. **Tagged Markdown**, `<base>.tagged.md`, laid out like this:
   ```markdown
   First Last

   Town, ST · email · phone

   Month D, YYYY

   Dear Hiring Manager,

   Opening: the role, and their reason if they gave one. <!-- f: ans-why-... -->

   One or two paragraphs of evidence from the facts they chose. <!-- f: job-... res-... -->

   Close: thanks, and that they'd welcome a conversation. <!-- f: none -->

   Sincerely,

   First Last
   ```
   Keep a blank line between every line shown, or Markdown joins them. One paragraph per
   line. 250 to 400 words. Every paragraph ends with its tag. Use `none`
   only for a paragraph that says nothing about the candidate.
2. **Check it**, and fix until it reports 0 problems:
   `python3 "${CLAUDE_PLUGIN_ROOT}/shared/check_resume.py" --letter resumes/<name>/facts.yaml resumes/<name>/<base>.tagged.md`
3. **Strip, then make the Word and PDF copies**:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/shared/check_resume.py" --strip <base>.tagged.md > <base>.md
   pandoc <base>.md -o <base>.docx
   python3 "${CLAUDE_PLUGIN_ROOT}/shared/make_pdf.py" <base>.md
   ```
   It must fit one page. If `make_pdf.py` exits 3, shorten the letter yourself (it's your
   prose, not their facts) and run it again. Read the PDF back to check that the text comes
   out in order.
4. **Notes.** Add a `## Cover letter` section to `<notes>.md`: which facts and answers each
   paragraph uses, posting requirements the letter doesn't address and why, the checker's
   summary line, and that it proves consistency with the fact file, not truth.

## File names

Same pattern as the resume, with `Cover-Letter` in place of `Resume`:
`First-Last-Cover-Letter-Employer` (`.tagged.md`, `.md`, `.docx`, `.pdf`), e.g.
`Jordan-Rivera-Cover-Letter-Meridian-Health-Clinics.pdf`. The notes file is
`First-Last-Notes-Employer.md`, shared with the resume for that posting, and the posting is
`First-Last-Posting-Employer.md`. Use `Candidate` for `First-Last` until the name is known.

Keep the chat reply short: where the files are, and anything they still need to answer.
