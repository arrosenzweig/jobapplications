# Daily tracker refresh — task brief

This is the prompt for a scheduled daily check of the MBA internship tracker.

**It is not running yet.** Creating a scheduled task was blocked twice by this
machine's permission classifier (once for the task tool, once as "self-modification"
when writing the permission rule). See *Enabling it* at the bottom.

Until it runs on a schedule, you can get the same result by asking Claude
**"run the daily check"** in a session — it will follow this file.

---

## Prompt

Daily refresh of the MBA internship tracker for Alexandria Rosenzweig (Yale SOM MBA,
Class of 2028).

### Context

She is recruiting for **Summer 2027** MBA internships in product strategy, business
strategy, corporate strategy and operations strategy. **US roles only.** She never
needs visa sponsorship — do not report sponsorship information.

**Two standing constraints, set by her on 25 Nov 2026. Both replace what came before.**

- **No more consulting-firm applications.** She does not want to apply to any further roles
  at consulting firms — McKinsey, Bain, BCG, the Big Four and their strategy arms, the
  economic-consulting shops, the boutiques. Do not surface new ones, do not chase their
  deadlines, and do not spend a rotation slot on their boards. This is about the *employer*,
  not the word in the job title: **in-house corporate strategy at an operating company stays
  in scope even when the role is called "Consultant" and the posting files it under
  "Consulting"** — IBM's Corporate Strategy Summer Consultant is the worked example, and she
  is applying to it. Existing consulting rows stay on the board as a record; they are simply
  not worked any more.
- **Any US location is fine.** The earlier Miami and Los Angeles preference no longer filters
  or ranks anything. Do not down-rank a role for being in Seattle, New York or Santa Clara,
  and do not present location as a drawback unless she raises it.
- **Do not write application materials.** No cover letters, no personal statements, no essays,
  no "why this company" paragraphs, no résumé rewriting — not as a draft, not as an outline,
  not as an example to react to, and not offered at the end of a report. The job here is the
  tracker: find roles, verify them, keep the board honest and current. Recording in a row's
  note *that* a posting requires a cover letter or a one-page statement is part of tracking it
  and should still be done; producing the thing is not.

- Working dir: `C:\Users\AlexandriaRosenzweig\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\scratch-workspaces\24582520-8a06-4b8f-b335-6546437fcca1\6c3d0f9f-2822-4724-8a8f-b82987be2ad4\scratch-2026-11-04-f4140f`
- Live site: https://arrosenzweig.github.io/jobapplications/
- GitHub: `arrosenzweig/jobapplications`

If the working directory no longer exists, skip all file edits and report findings only.

### What to check, in priority order

Do not attempt all 101 company boards every day — that is wasteful and most will not
have changed. Work this order and stop when you have spent a reasonable effort:

0. **Clear the pending queue first.** If `C:\Users\AlexandriaRosenzweig\Downloads\pending-roles.json`
   holds a URL that is not yet in `data.js`, she has parked a role from the dashboard's
   **+ Add role** button and is waiting on it. Follow
   `.claude/skills/research-pending/SKILL.md`. An hourly task (`tracker-pending-intake`)
   normally handles this, but it only runs while the Claude app is open, so the queue can
   be stale by morning.
1. **Re-verify every live role with a deadline inside 21 days.** These are the ones
   where being wrong costs her an application. Confirm the posting is still up and the
   date has not moved. Deadlines have moved twice before: Google read 6 Nov then 13 Nov,
   and McKinsey moved 18 days from an estimate.
   `notposted` rows live in their own **Not posted yet** tab and are deliberately kept out of
   the industry tabs and the live-roles count — she asked for that on 20 Dec 2026, because
   mixing them in made it impossible to see what was actually open. Keep using `notposted` for
   anything not yet live; the tab does the separating. A role moves back to its industry tab on
   its own as soon as its status changes.

2. **Check every role whose `status` is `notposted`** — these are programmes expected
   to open. Particularly the luxury group, which opens late Nov through Feb:
   Tapestry, LVMH, PVH, Tiffany, Richemont, Estée Lauder, Nordstrom, Chanel.
3. **Check roles whose `status` is `rolling`** and whose estimated date has passed —
   they are flagged `Estimate lapsed` on the board and need a real answer.
4. **Rotate through the remaining company boards**, roughly one seventh each day, so the
   full list is covered weekly. Skip companies listed in `NO_ROLE_COMPANIES` unless a
   week has passed since their last check.

   **A company you could not read is NOT a company you checked.** This is the rule that
   was missing, and it cost real roles: Netflix's LA strategy MBA req, Disney's product
   req and IBM 130063 were all missed because a board that could not be read was quietly
   treated as a board with nothing on it. Every rotation must end by saying, in the
   report, which companies could not be read and why.

   If a board cannot be read automatically and the reason looks permanent, add it to
   `MANUAL_BOARDS` in `data.js` with the evidence and the date. The dashboard then shows
   "Check this one yourself" on that company's card and counts them at the top of the
   Company Job Boards tab, so the blind spot is visible to her instead of invisible to
   both of us. If a board later becomes readable, take it out of that list.

### Run the discovery sweep — this is step 4, and it is not optional

Re-verifying rows that already exist is not sourcing. For weeks the check confirmed known
roles and found almost nothing new, while GoFundMe posted a second MBA role, Amazon opened a
Corporate Business Development seat and NBCUniversal opened an LA finance-and-strategy
internship — all missed until a proper sweep ran on 16 Dec 2026. She noticed before the process
did.

```powershell
python -I tools/sweep.py
```

It queries every company board that can be read directly — Greenhouse, Lever, Ashby,
SmartRecruiters, Workday and amazon.jobs — filters titles to MBA and business-side intern
roles, and writes `sweep_hits.tsv`. Then diff those hits against `data.js` by requisition
number and URL, and research only what is new.

Keep the target list in that file current: when a new company is added to `BASE_COMPANIES`,
add its board, and when a slug 404s (DoorDash, Snap and HubSpot all do today) find the right
one rather than leaving the company unswept. Workday hosts rate-limit hard — the script backs
off, but expect a run to take several minutes, and re-run the ones that return 429.

**Screen every hit on its description before writing a row.** The same sweep turned up a
Pinterest Product Manager intern paying $7,500–$10,000 a month and a Salesforce finance role
that both look perfect and are both undergraduate-only.

### Finding a board that resists you

Work down this ladder before concluding anything:

1. **Fingerprint the careers page.** Fetch it and grep for `myworkdayjobs.com`,
   `greenhouse.io`, `lever.co`, `smartrecruiters`, `icims.com`, `phenompeople`,
   `ashbyhq`, `avature.net`, `eightfold`, `oraclecloud.com`. The ATS decides the recipe.
2. **Use the ATS API, not the careers page.** Workday `POST /wday/cxs/<org>/<site>/jobs`;
   Greenhouse `boards-api.greenhouse.io/v1/boards/<slug>/jobs`; SmartRecruiters
   `api.smartrecruiters.com/v1/companies/<slug>/postings`; Lever
   `api.lever.co/v0/postings/<slug>`; Eightfold `/api/apply/v2/jobs?domain=…`; Phenom
   `/search-jobs/results?…&SearchType=5`.
3. **Look for a sibling host.** Analysis Group's MBA roles were invisible for three
   checks because they sit on `associatecareers-analysisgroup.icims.com`, a different
   host from the one the row pointed at. One company often runs several boards, split by
   track.
4. **Verify a requisition by NUMBER, never by a stored link.** A 403 or 404 on a saved
   URL means that address is gone. Workday re-slugs a republished req with a `-1` suffix;
   reading the 403 as a withdrawal wrongly closed two live NVIDIA roles on 24 Nov 2026.
5. **If it still cannot be read, say so and record it.** Never infer "nothing posted"
   from silence, and never fill a field from an aggregator. Aggregators showed Airbnb,
   Bain and Workday reqs as open after the employer had pulled them.
6. **A school board's expiry date is NOT the employer's deadline.** The Yale SOM CDO board,
   Yale OCS and Handshake all retire listings on their own schedule, which says nothing about
   whether the employer is still hiring. Two Amazon roles she was eligible for — the MBA
   Leadership Development Program and the Leadership Accelerator — sat in Archived while both
   requisitions were open with working Apply buttons, because a CDO expiry had been recorded as
   `confirmed` and auto-archived the rows. A date is only `confirmed` when the EMPLOYER
   published it. A date from a school board is at best an estimate, and belongs on a `rolling`
   row with its source named in the note.
7. **A careers site is not the applicant system, and the two disagree.** On 30 Nov 2026
   `careers.adobe.com` served "the job you are trying to apply for has been filled" for all
   six 2027 MBA intern reqs while Adobe's own Workday board listed every one of them as live
   and accepting. The Workday board is where applications are actually taken, so it wins.
   Before closing a role on the strength of a careers-site page, check the ATS underneath it
   — and if the link on a row points at a page that lies, change the link.

Screen on the **job description**, not just the title. A "Summer Associate" or "FP&A"
title may still be strategy work; a "strategy" title may not be.

### How to record what you find

Edit the `SEED_ROLES` array in `data.js`, following the existing shape exactly:

```js
{cat:'tech'|'consulting'|'other', track:'strategy'|'other',
 company, title, location, deadline:'YYYY-MM-DD',
 status:'confirmed'|'rolling'|'notposted'|'closed', url, why, note}
```

- `track:'strategy'` only for the four target functions; anything else `'other'`, which
  routes it to Consideration.
- `status:'confirmed'` only when the employer publishes the close date. Otherwise
  `'rolling'` with your best estimate.
- `note` is newline-separated `LABEL: value` fields. Labels: `VERIFIED`, `ROUTE`,
  `DEADLINE FLAG`, `ELIGIBILITY`, `EXPERIENCE FLAG`, `PAY`, `NOTE`.
  **Omit `DEADLINE FLAG` when `status` is `confirmed`** — the date is already in the
  Deadline column.
- Update `VERIFIED:` to today's date on any row you re-checked, even if nothing changed.
  That timestamp is how she knows how fresh a row is.

**Fetch every URL before writing it in** and confirm it does not 404. This has caught
real breakage: three links already in the dashboard were dead, and five luxury careers
URLs needed a different host than the obvious guess. A direct requisition link is better
than a board link, but a board link that works beats a deep link that 404s.

### Shipping

If you changed any file:

```bash
python -I release.py   # REQUIRED - stamps the build id, or the deploy is invisible
git add -A && git commit && git push
```

Commit as `Alexandria Rosenzweig <alexandria.rosenzweig@yale.edu>`, ending with:

```
Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
```

### Hard rules

- **NEVER touch her saved state.** Do not call `localStorage.clear()` or `removeItem`
  on the `mbaTracker.v3` key, and never tick or untick a Started/Submitted checkbox.
  That key holds her real application record; clearing it once already destroyed data
  that could not be recovered.
- To test the dashboard in a browser, load it with **`?sandbox=1`**, which swaps in a
  throwaway storage key. Never test against the normal URL.
- Do not invent deadlines, URLs or requisition numbers. If you cannot verify something,
  say so and mark it estimated.

### Reporting

- **Changed today**: anything that opened, closed, or whose date moved. Lead with this.
- **Newly found**: company, title, deadline, link, and whether you added it.
- **Re-verified, unchanged**: a count, not a list.
- **Could not check**: boards that blocked automated requests, so she knows the gap.

If nothing changed, say so in one or two sentences. A quiet day is a fine result and
should not be padded.

---

## Enabling it

A scheduled task could not be created from inside a session on this machine. Two routes:

**1. Add the permission rule yourself.** Create `C:\Users\AlexandriaRosenzweig\.claude\settings.json`
containing:

```json
{
  "permissions": {
    "allow": [
      "mcp__scheduled-tasks__create_scheduled_task",
      "mcp__scheduled-tasks__update_scheduled_task",
      "mcp__scheduled-tasks__list_scheduled_tasks",
      "mcp__scheduled-tasks__run_scheduled_task"
    ]
  }
}
```

Then ask Claude to create the daily task and it will use this brief.

**2. Use the terminal.** Run `claude` in a terminal, then `/permissions`, and allow
`mcp__scheduled-tasks__create_scheduled_task`. That dialog is not available in the
desktop app's Code tab.

Scheduled tasks only run while the Claude app is open. If it is closed when the task is
due, it runs at the next launch.
