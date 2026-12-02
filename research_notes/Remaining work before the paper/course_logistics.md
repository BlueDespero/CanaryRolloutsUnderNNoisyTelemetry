# Remaining AA228/CS238 (Autumn 2026) course obligations from 24 Nov 2026: deadlines, requirements, audit trail, Ed questions

Research date: 2026-11-24 (Tuesday). Day counts are calendar days from 24 Nov.

**Source provenance (read first).**
- **Live course site unreachable this session.** `curl` to https://aa228.stanford.edu/ and /final-project/ failed with "CONNECT tunnel failed, response 403", and WebFetch returned "getaddrinfo ENOTFOUND aa228.stanford.edu" (both on 24 Nov). The same block was hit on 18 Nov (`research_notes/Canary POMDP paper template/course_format_and_rubric.md`, provenance note). To re-read the site from a cloud session, aa228.stanford.edu has to be added to the session's allowed network hosts.
- **Primary source** is the verbatim copy of the course pages saved on 11 Nov: `research_notes/Canary rollout POMDP project plan/course_requirements.md` (abbreviated **CR**). It quotes https://aa228.stanford.edu/ and https://aa228.stanford.edu/final-project/ (both WordPress-modified 2026-10-22) and the schedule sheet https://docs.google.com/spreadsheets/d/1ZvG0SdesUP1hs7TOZUa2ctn9lcbQE4sKsYcXoWXrJxI/edit?usp=sharing (tab `2026-autumn`).
- **Secondary** is `research_notes/Canary POMDP paper template/course_format_and_rubric.md` (abbreviated **FR**, 18 Nov).
- **Live checks on 24 Nov came only from web-search summaries**, which the search tool writes itself. Those findings are marked **[snippet, unverified]**. Ed (https://edstem.org/us/courses/100578/discussion), Gradescope (https://www.gradescope.com/courses/1104743) and Canvas sit behind Stanford login and were not checked. Any date change would be announced there.
- Claude Code documentation (code.claude.com) was reachable and read live on 24 Nov.

---

## Q1. Exact deliverables and deadlines from 24 Nov onward, and what competes for time

### Takeaway
Two graded final-project obligations remain:
- **the final report**, a 4–6 page PDF on Gradescope, due **Fri 4 Dec 2026, 5pm Pacific (10 days)**; and
- **two 1-page peer reviews**, PDFs on Gradescope, due **Fri 11 Dec 2026, 5pm Pacific (17 days)**.

Each has a 72-hour penalty-free grace window, then zero credit. By the derived dates, the grace ends Mon 7 Dec and Mon 14 Dec at 5pm. Nothing else is due:
- the course has **no final exam** (the grading breakdown sums to 100% without one);
- the last quiz (Quiz 2) was on **29 Oct** [snippet, unverified];
- Project 3 was due 20 Nov, with grace to 23 Nov, and is done.

The only competing calendar items are two Week-10 lectures, on 1 Dec and 3 Dec.

### Cited Findings

**Dated checklist (all times 5pm Pacific = PST, UTC−8)**

| Date | Days from 24 Nov | Item | What it requires | Source |
|---|---|---|---|---|
| Tue 24 – Fri 27 Nov | 0–3 | Thanksgiving week. No lectures or deadlines in the schedule | Unscheduled working time. The project's own plan stops new experiments Fri 27 Nov (D57) | CR §1 Inferences; schedule sheet (no rows between 20-Nov and 1-Dec); `docs/decisions.md` D57 |
| Sun 29 Nov | 5 | Project's own freeze, not a course deadline | `/code-review`, tag `paper-freeze`, final figures run, merge, `/export` | `docs/handover.md` §4 row 5, §5 row 7; D57 |
| Tue 1 Dec | 7 | Lecture "World Models" (reading ch. 14) | Attendance only; no deliverable | CR §1, §6 (schedule sheet) |
| Thu 3 Dec | 9 | Lecture "Policy Validation, Implications, and Summary" | Attendance only; no deliverable | CR §1, §6 |
| **Fri 4 Dec** | **10** | **Final Project (paper option)** | 4–6 page PDF, "typical conference style with an abstract, introduction, etc.", on Gradescope; AI disclosure at the end; prose in the student's own words | CR §1–2 (schedule row "4-Dec, Due: Final Project"); [Final Project](https://aa228.stanford.edu/final-project/) |
| Mon 7 Dec | 13 | End of the 72-h grace for the paper (**derived**) | After this, 0 credit | CR §1 (late policy, "0% penalty for 72 hours (no questions asked) after each assignment deadline (not quizzes!), after which you receive 0 credit") |
| ? (after 4 Dec) | — | Peer-review papers assigned | Two random classmates' papers (or videos). **Release date not published** | CR §1, §7; Gap below |
| **Fri 11 Dec** | **17** | **Peer reviews (2), Finals Week** | Two 1-page PDFs on Gradescope; answer Smith 1989 §4; no reviewer name; graded on "quality and constructiveness" | CR §1 (schedule row "Finals Week, 11-Dec, Due: Peer review") |
| ~11 Dec | 17 | Local Claude Code transcripts from 11 Nov reach the default 30-day retention | Export or archive before then (see Q2) | [Sessions docs](https://code.claude.com/docs/en/sessions) |
| Mon 14 Dec | 20 | End of the 72-h grace for peer reviews (**derived**) | Not confirmed that Gradescope stays open in finals week | CR §1 Inferences |

**Weights and requirements.**
- Grading: "Final project: 28% — 3% Proposal — 3% Status Update — 20% Paper or Video — 2% Peer Review". The other components are "Projects 31% (1/10/10/10), Midterms 41% (1/20/20), extra credit up to 2%" — [Home, Grading](https://aa228.stanford.edu/) via CR §3. These add to 100%, so there is no final-exam component.
- Paper spec, verbatim: "Write a 4-6 page paper ... typical conference style with an abstract, introduction, etc. ... The experiments should be described in sufficient detail so that someone with a reasonable background in the area could reproduce your results." Templates: AAAI, AIAA, NeurIPS, IEEE "or ... another conference of your choice". Required file: "Write-up — Must be in PDF format". — [Final Project](https://aa228.stanford.edu/final-project/) via CR §2
- Final report rubric: 120 points (20 for "Submitted" plus ten 10-point criteria), "scaled to a score out of 20" — CR §3; the full table is in FR Q2.
- The grace mechanics are applied Friday 5pm → Monday 5pm on the Project 3 page: "Penalty-free grace period until 5 pm on Monday, 23 November" — [Project 3](https://aa228.stanford.edu/project-3/) via CR §1.
- Alternative format: a video ("2-3 minutes for individuals", MP4) instead of the paper — CR §1–2. Not this project's plan.
- **Quizzes [snippet, unverified].** A 24 Nov search summary of the "Quiz Policy - AA228/CS238" page said Quiz 2 was "Oct. 29, 9:00–10:20 AM PT", in person during lecture, with a testing-center window "between October 29, 9AM and November 1, 9AM". It also said that "If you score below 70% on a quiz, you have the opportunity to write a reflection on the problems you missed" — [Quiz Policy](https://aa228.stanford.edu/quiz-policies/); [search hit ?p=1659](https://aa228.stanford.edu/?p=1659). The late policy's "(not quizzes!)" confirms quizzes are a separate item — CR §1.
- **Extra credit (optional, competes for time).** Up to +2% for a ≤5-minute "Teaching" office-hours talk on "one section of the textbook ... relating it to a topic you are passionate about", with a Google Form 24 h in advance — [Office Hours](https://aa228.stanford.edu/officehours/) via CR §6.
- **Code or video submission: none.** "No deliverable named 'milestone', 'poster', 'presentation', 'code submission', or 'demo day' appears on the Final Project page or the schedule; the only 'Required Files' are the PDFs / MP4" — CR §1.
- **Do not confuse with AA228V.** AA228V (Validation of Safety Critical Systems) had its peer review due Mar 20, 2026. That is a sibling course and not this one — [aa228v final project](https://aa228v.stanford.edu/final-project/) (search hit, 24 Nov).

### Inferences
- **Dates.** 4 Dec and 11 Dec 2026 are Fridays; 7 Dec and 14 Dec are Mondays (checked with a calendar computation). Thanksgiving 2026 is Thu 26 Nov, which matches the empty schedule rows.
- **Plan to Friday.** Treat Fri 4 Dec 5pm as the real deadline. The grace window is a contingency. The 20 "Submitted" points (about 3.3% of the course grade) are lost only by missing the grace window, so a complete on-time PDF matters more than last-minute polish (CR §3 Inferences).
- **No competing exam load.** The final weeks are free apart from lectures. The likely competition is **other courses' finals** in Finals Week (7–11 Dec), which overlaps the peer-review window. This cannot be checked from here.
- **Quiz reflections.** If a quiz reflection option exists and applies (score below 70%), its deadline is unknown. Check Ed or Gradescope.
- **Using the grace on the paper costs reviewing time.** Peer-review papers can only go out once the final reports are in. If staff wait for the grace window to close (Mon 7 Dec), reviewers get about 4 days (to Fri 11 Dec). This is an inference; the release timing is not published.

### Gaps
- The exact Gradescope open/close timestamps, and whether the grace applies to the final report and peer reviews exactly as derived. Requires login.
- When peer-review papers are released, and how (a Gradescope peer-review assignment or another mechanism). Not published on the site.
- Any Ed or Canvas announcement after 11 Nov that changed a date. The site could not be re-read on 24 Nov.
- The quiz dates come only from a search summary, not a page read.

---

## Q2. AI-use disclosure requirements and the audit trail (commit trailers, exported transcripts, /export)

### Takeaway
The syllabus requires "an AI disclosure statement at the end of your written report, identifying any AI tools used and the purpose for which each was used". It sets no format or length, and does not say whether the statement counts toward the 6 pages (staff questions 6 and 7, both still unanswered). The course does not ask for transcripts or logs to be submitted; the audit trail is the project's own choice (CLAUDE.md).

The trail is uneven:
- **Commit trailers are in place.** 267 of 268 commits carry `Co-Authored-By: Claude Opus 5.5`.
- **No transcript has been exported into the repo yet.**
- **Local transcripts are deleted after 30 days by default**, so sessions from 11 Nov go at about 11 Dec.

`/export [filename]` writes the current conversation as plain text. Cloud sessions keep their history on claude.ai/code and can be shared by link.

### Cited Findings
**Course rules.**
- Disclosure, verbatim: "Projects should also include an AI disclosure statement at the end of your written report, identifying any AI tools used and the purpose for which each was used because this practice will ensure you are holding yourself accountable in your AI usage and learning the course material. Students uncertain whether a particular use falls within course policy should ask a TA." — [Home, LLM Usage Policy](https://aa228.stanford.edu/) via CR §2, §4
- Final-project AI policy, verbatim: "You may use AI tools to generate, revise, and debug code, and you may incorporate AI-generated code directly without retyping it. You must review and test the code you use, understand the underlying methods, and be able to explain how your implementation works. Your choices of methods, evaluation of results, and conclusions must reflect your own understanding and judgment. You remain responsible for the accuracy of your code. We still expect your written work (e.g., proposal, status update, and final report/slides) to be in your own words." — [Final Project](https://aa228.stanford.edu/final-project/) via CR §4
- Nothing is specified on format, length or page-limit treatment: "No stated policy on ... the required format/length of the AI disclosure statement"; "Whether the AI disclosure statement and references are excluded from page limits ... is not stated" — CR §4 Gaps.
- **Precedent the course has already accepted.** The proposal's "5. AI disclosure policy" section was a bullet list of uses placed before References — FR Q3 (`docs/AA228_CS238_Project_Proposal___Cezary_Troska.pdf` p. 2).
- Project defaults: staff Q6 "References excluded; appendix allowed but not graded"; Q7 "Short table + a statement that the prose is the student's own"; Q9 "Keep code strictly separate [from Project 3]; say so in the disclosure". The Answered section still reads "_None yet._" — `docs/staff-questions.md`.

**What the repo already holds as evidence** (checked 24 Nov with `git log --all`):
- 268 commits, of which 267 carry `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- 176 commits also carry a `Claude-Session:` URL.
- The commits run from 11 to 18 Nov on the current branch.
- No exported transcript file is tracked. `git ls-files` shows only experiment logs (`results/*/..._log.txt`), and there is no `ai_logs/` or transcripts folder.
- The disclosure facts drafted for the status update name "Claude Code (Anthropic; Claude Fable 5.2 and Claude Opus 5.5)" — `docs/status-update-kit.md` lines 66–73. Every commit trailer names only Opus 5.5 (see Inferences).
- The project's own rules: "commits carry the Co-Authored-By trailer, and transcripts should be exported (`/export`) per iteration since local transcripts expire after 30 days" — `CLAUDE.md`, "Course rules". The handover says to "Export the transcript of each session (`/export`) before switching machines; local transcripts are not synced" — `docs/handover.md` §6. The 29 Nov freeze step includes `/export` — `docs/handover.md` §4.

**How /export and transcript storage work** (Claude Code docs, read 24 Nov):
- `/export [filename]`: "Export the current conversation as plain text. With a filename, writes directly to that file, and on v2.1.327 or later refuses one that already exists. Without, opens a dialog to copy to clipboard or save to a file" — [Commands](https://code.claude.com/docs/en/commands).
- "`/export` produces a rendered transcript for a person to read." For structured data the docs list `claude -p --output-format json`, `claude -p --resume <session-id>`, the `transcript_path` field given to hooks ("A `SessionEnd` hook can archive the transcript when a session ends"), and the Agent SDK — [Sessions, "Export and locate session data"](https://code.claude.com/docs/en/sessions).
- Storage: "By default, Claude Code stores transcripts as JSONL at `~/.claude/projects/<project>/<session-id>.jsonl`". "The entry format is internal to Claude Code and changes between versions ... use `/export` or the script interfaces instead." The 30-day retention can be changed with `cleanupPeriodDays` in `settings.json` — [Sessions, "Where transcripts are stored"](https://code.claude.com/docs/en/sessions).
- Session lists are per surface: "The desktop app, claude.ai/code, and the VS Code extension each keep their own session list" — [Sessions](https://code.claude.com/docs/en/sessions).
- Naming: `/rename [name]` names the session. In cloud sessions, `/rename` takes the value as an argument — [Commands](https://code.claude.com/docs/en/commands); [Cloud sessions, "Manage context"](https://code.claude.com/docs/en/claude-code-on-the-web).
- Cloud sessions "support built-in commands that produce text output. Commands that only run in the terminal interface, such as `/resume`, aren't available." When the VM expires after inactivity, "Restored: your conversation history". Archived sessions stay listed at claude.ai/code/sessions → **Archived**. "Deleting a session permanently removes the session and its data" — [Use Claude Code in the cloud](https://code.claude.com/docs/en/claude-code-on-the-web).
- Long sessions get compacted: "If Claude Code has compacted the cloud session ... the earlier messages it summarized aren't copied to your terminal ... To read the original messages, scroll up in the cloud session on claude.ai" — [Use Claude Code in the cloud](https://code.claude.com/docs/en/claude-code-on-the-web).
- Sharing by link: "recipients see the conversation so far, with Claude's tool calls and their results", including "file contents that Claude read", "Credentials: keys or tokens that appear in a message, a file, or command output", and "Your display name". On Pro and Max plans the visibility options are **Private** and **Public**. "Check the session before you share" — [Share a cloud or Remote Control session](https://code.claude.com/docs/en/share-sessions).

### Inferences
**Disclosure content checklist** (facts only; the student writes the wording, per D7). Expanded from FR Q3:
- (a) **Each tool and model by name.**
  - Reconcile the models first. The kit says "Fable 5.2 and Opus 5.5", but every trailer says Opus 5.5.
  - If Fable 5.2 ran only as research subagents, say so. If it never ran, drop it.
  - The disclosure should match the evidence.
- (b) **Each purpose:**
  - literature and data search;
  - code and tests;
  - the SARSOP wrapper;
  - running experiments;
  - figures and tables (including any table or caption text Claude drafted);
  - critique and rubric checks;
  - LaTeX help, if any;
  - the paper template skeleton.
- (c) **What the student did:** reviewed, tested and understood the code; made the modelling and evaluation choices (`docs/decisions.md` records who decided each); wrote all prose.
- (d) **An audit-trail pointer:** commit trailers, plus exported transcripts on request.
- (e) **Project 3:** no code was shared with it (staff Q9).

**Placement.** Put the disclosure after the Conclusion, as a short titled section, before or after References ("at the end"). Keep it short (3–6 lines or a small table) so it fits inside 6 pages if staff say it counts (Q6/Q7 open).

**Transcript audit trail (recommended actions, in order):**
1. **Before ~11 Dec (30 days after the first session on 11 Nov)**, on the Windows machine:
   - run `/export docs/ai-log/<session-name>.txt` (any path) from each local session still resumable; or
   - raise `cleanupPeriodDays` in user `settings.json` now, so nothing ages out before grading.

   Which of these to do is the user's choice. Either is consistent with the docs above.
2. **Cloud sessions** (this one included). History persists on claude.ai/code until deleted, so there is no 30-day local sweep. But an `/export` file written inside a cloud VM sits on the VM's disk; it must be committed or copied off before the VM is reclaimed (inference from "Environment expired"). A private share link is a further option: keep it Private and share only if staff ask, because a shared session exposes file contents and the display name.
3. **Review exported text before giving it to anyone.** Transcripts contain file contents, paths and possibly the student's name or email (also noted in `research_notes/Canary rollout POMDP project plan/claude_code_commands.md` line 471).
4. **Do not paste transcripts into the paper.** The course asks only for a statement. The transcripts back the statement up if a TA asks.

**Paper template.** The "own words" rule covers the final report, so any AI-built template must hold structure only (FR Q6). Captions and table text written by Claude are borderline: rewrite them, or disclose them.

### Gaps
- The format, and the page-limit status, of the disclosure: staff Q6/Q7 still unanswered; Ed not checked.
- Whether staff expect transcripts or logs on request. No course text mentions them.
- Whether `/export` in a cloud session offers the save dialog, or only a filename write to the VM's disk. The docs say cloud sessions support commands "that produce text output", but the `/export` dialog behaviour there is not documented. Unverified.
- Which local sessions still exist on the Windows machine. Not visible from this cloud session.

---

## Q3. Peer review: what the student will do, when papers are assigned, AI constraints

### Takeaway
Each student is randomly assigned two classmates' papers (or videos) and writes **two 1-page PDF reviews** without their name. Each review answers the seven Section 4 questions of Alan Jay Smith's "The Task of the Referee" (1989), without a publish/reject recommendation. The reviews are submitted on Gradescope by **Fri 11 Dec, 5pm**, are worth 2% of the grade, and are marked on "quality and constructiveness".

When papers are assigned is **not published**. Under the course's "written work in your own words" rule and the project's D7, the review **prose must be the student's**. Claude may only help with reading support (e.g. explaining a method the reviewed paper uses), never with the review text.

### Cited Findings
- Verbatim: "you will be randomly assigned two student papers (or videos) to peer review in the spirit of a real conference or journal article review." "Each person will be assigned 2 reviews. Each of your reviews should be 1 page. You will be graded according to the quality and constructiveness of your review. Your reviews will be provided anonymously to the authors, so please do not include your name in your review." Required files: "Review write-ups (2 files) — Must be in PDF format". "The reviews are worth 2% of your grade." — [Final Project, Peer Review](https://aa228.stanford.edu/final-project/) via CR §1
- "The task of the referee is outlined in this article by Alan Jay Smith. Although you will not be making recommendations for or against publication, you will need to answer the questions listed in Section 4 of Smith's article. Throughout your review, we encourage you to be kind and constructive." — [Final Project](https://aa228.stanford.edu/final-project/) via CR §7
- Smith 1989 §4 headings, verbatim and in order:
  1. "What is the author trying to do?"
  2. "Is the goal of this paper significant?"
  3. "Is the method of approach valid?"
  4. "Is the actual execution of the research correct?"
  5. "Are the correct conclusions being drawn from the results?"
  6. "Is the presentation satisfactory?"
  7. "What did you learn?"

  Source: [Smith 1989, CSD-89-511](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/CSD-89-511.pdf) via CR §7; tech-report record [Berkeley 6154](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/6154.html). Copies of the paper also appear at [U. Delaware](https://www.eecis.udel.edu/~pollock/879tools/taskofthereferee.pdf) and [UMBC](https://userpages.cs.umbc.edu/nicholas/601/r4065.pdf) (24 Nov search hits; not re-read).
- The sub-questions most likely to matter (e.g. "If the simulation is stochastic, are confidence intervals on the results given?"; "Are the figures and tables well labeled?") are quoted in CR §7 and FR Q5.
- Learning outcome the review serves: "You will be able to critique approaches to solving decision problems (peer review)." — [Home, Learning Outcomes](https://aa228.stanford.edu/) via CR §3
- Past peer-review examples exist behind Stanford login (SharePoint): https://office365stanford-my.sharepoint.com/:f:/g/personal/mykel_stanford_edu/En0aD49Jh75Hr5mKllbzG-YBAzsYkoqlG1djx7JuOIanQw?e=PU3IlB — CR §5
- AI rule: "We still expect your written work (e.g., proposal, status update, and final report/slides) to be in your own words" — CR §4. Project rule D7: "The status update, paper and peer reviews must be the student's own text; Claude supplies facts, tables, figures and critique only" — `docs/decisions.md` D7 and `CLAUDE.md` "Course rules" ("Prose for the status update, final paper, and peer reviews must be the student's own").
- A Stanford CS326 page also tells students to use Smith's Section 4 questions and not to make publication recommendations. It is a different course, but it shows the same convention — [CS326 review guidelines](https://web.stanford.edu/class/cs326/review.html) (24 Nov search hit).

### Inferences
**What the student does (expected workflow):**
1. Watch Gradescope or Ed for the assignment, which is likely after 4 Dec or after the 7 Dec grace end (inference).
2. Read both papers.
3. Write two 1-page PDFs, each structured by the seven Smith questions, with no name in the text, PDF metadata or filename. Check PDF metadata, since LaTeX or Word can embed the author name.
4. Upload both to Gradescope by Fri 11 Dec, 5pm.

**Budget.** About 2–3 hours per review is reasonable for 1-page reviews (judgement, not a course figure). Reserve time in 8–11 Dec, which overlaps other courses' finals.

**AI use in reviews.**
- The "e.g." list in the course rule (proposal, status update, final report/slides) does not name peer reviews, but they are "written work", and D7 explicitly covers them.
- Whether an AI disclosure is expected on the reviews is not stated. The disclosure sentence says "at the end of your written report", which reads as the final report only.
- **Confidentiality risk:** pasting a classmate's unpublished paper into an AI tool is a separate concern the course does not address. Ask a TA, or avoid it.

**Using the review questions on the student's own paper.** The same seven questions are what classmates will ask of the student's own paper; FR Q5 maps each question to a paper section.

### Gaps
- The date papers are assigned and the mechanism (Gradescope peer-review feature or manual release). Not published; requires Ed or Gradescope.
- Whether the 72-h grace applies to peer reviews in finals week. Derived only.
- Whether a review rubric exists beyond "quality and constructiveness". None is published.
- Whether AI help (for example, explaining an unfamiliar method in the assigned paper) is allowed for reviews, and whether a disclosure is needed. Not addressed by the course; ask a TA.
- Whether reviews feed into the author's grade. Not stated (FR Q5 Gaps).

---

## Q4. Changes on the live course site since 11 Nov

### Takeaway
**Could not be checked directly.** aa228.stanford.edu is blocked from this cloud session (403 / ENOTFOUND). Search snippets found nothing contradicting the 11 Nov copy; the Final Project page snippet matched on 18 Nov (FR provenance note). The student should look at Ed announcements and Gradescope before drafting, because changes would appear there.

### Cited Findings
- 24 Nov access attempts: `curl https://aa228.stanford.edu/` → "CONNECT tunnel failed, response 403". WebFetch → "getaddrinfo ENOTFOUND aa228.stanford.edu" (this session).
- 18 Nov: a search snippet of the live Final Project page "still matches CR"; "No evidence of a change since 11 Nov was found" — FR provenance note.
- 24 Nov searches returned the Quiz Policy page (Quiz 2 on 29 Oct) [snippet, unverified]. They returned no AA228 page about the final project or peer review dates — [Quiz Policy](https://aa228.stanford.edu/quiz-policies/).
- Known internal inconsistency on the site, still unresolved: the Final Project page says "The proposal is worth 5% of your grade", while the syllabus says "3% Proposal". This no longer affects remaining work — CR §3.
- The Contact page links a stale Ed course ID (84961). The current Ed is https://edstem.org/us/courses/100578/discussion — CR §7.

### Inferences
- The site's WordPress pages were last modified 22 Oct as of 11 Nov (CR provenance). Course staff usually announce late changes on Ed rather than by editing pages, so **Ed is the place to check**.
- To re-read the site from a cloud session, add aa228.stanford.edu to the environment's allowed hosts; this needs the user's approval. Alternatively, read it on the user's own machine.

### Gaps
- Any site, Ed, Canvas or Gradescope change after 11 Nov. Not verifiable from here.
- Any status-update feedback from staff (Gradescope), which may already answer some staff questions.

---

## Q5. Questions to post on Ed before drafting (deadline-critical)

### Takeaway
Post **one private Ed post now (24–25 Nov)** with closed yes/no questions and stated defaults, so answers arrive before the 29 Nov freeze and the 4 Dec deadline. Questions 1–3 change the paper's layout and must be settled first. Questions 6–8 are new from this research. The student writes the post in their own words; the list below gives facts only.

### Cited Findings
- Open Ed-channel items in `docs/staff-questions.md`:
  - Q6 (references and appendix vs the 4–6 pages);
  - Q7 (disclosure format);
  - Q8 (citing the SARSOP binary);
  - Q9 (Project 3 overlap);
  - Q10 (MOMDP framing);
  - Q11 (episode counts and statistics).
- Phrasing advice already on file: "ask closed questions with a stated default ('I plan X because Y; would you recommend Z?') ... Give a commit-by date" — `docs/staff-questions.md` header.
- The syllabus invites this: "Students uncertain whether a particular use falls within course policy should ask a TA"; Ed posts "can be restricted to the course staff and may also be sent anonymously" — CR §4.

### Inferences
**Priority list for the Ed post (each with the default to state):**
1. **Page limit (staff Q6).** Do references, the AI disclosure and an appendix count toward 4–6 pages? Default: main text, figures and tables ≤ 6 pages; references, disclosure and a short appendix after. Biggest layout impact.
2. **Template (FR Q1).** Is a single-column JMLR-style class (as in the proposal) acceptable, or should it be one of the named conference templates? Default: IEEE conference, two columns.
3. **AI disclosure (staff Q7).** Is a short tool × purpose table plus "all prose is my own" acceptable, and should it name model versions? Default: yes, with model names.
4. **Captions and table text (new; FR Q6 Gap).** Do figure captions and table headers count as "written work in your own words"? Default: the student writes all captions; AI-generated tables of numbers are disclosed.
5. **Repository link (new; CR §2 Gap).** May the paper link a public code repository, and is an appendix of parameters read? Default: link if the repo is public; the main text stands alone.
6. **Peer-review timing (new).** When are review papers released, and does the 72-h grace apply to the 11 Dec reviews? Default: plan to submit by Fri 11 Dec.
7. **AI in peer reviews (new).** Is any AI help allowed when reading an assigned paper (e.g. explaining a method), given confidentiality? Is a disclosure needed on reviews? Default: no AI use on reviews.
8. **Transcripts (new, optional).** Do staff want AI transcripts or logs available on request? Default: kept privately, cited in the disclosure.
9. **SARSOP citation (staff Q8)** and **Project 3 overlap (staff Q9).** Lower priority; the defaults stand.

Questions on POMDP judgement (staff Q1–5, 18–22) were for the status update. Status-update feedback on Gradescope may already answer them; read it before posting.

### Gaps
- Whether staff reply on Ed within the 10 days left. Unknown; the defaults above are what to fall back on.
- Whether any of these were already answered in public Ed threads. Not visible without login; search Ed first to avoid duplicates.
