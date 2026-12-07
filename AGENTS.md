# How agents work in this repository

These rules apply to every agent that uses or edits a recipe here, in any harness (Claude Code, Codex, Cursor, Pi and others). `CLAUDE.md` links to this file. A recipe may add rules; these always hold.

Each rule states an **outcome that must hold**. A named mechanism is one example of meeting it.

## Everything here is public

This is an open-source repository under the Apache License 2.0. **Every artifact that reaches it is public and permanent**: files, commit messages, branch and tag names, pull request and issue text, comments, release notes and assets, and CI logs. Git history keeps them after later changes.

- Write each artifact for a public audience, as the human contributor who publishes it (section 8).
- Treat anything leaving your machine as published for good. Never include private data, personal paths, credentials, tokens or keys, or material you lack the right to publish under the licence (section 6).
- A person's own project (their files, names, places, events) stays with them. Only the generic method and synthetic or consented examples come here.

## 1. Start from the objective

- Work in this order: the person's objective, the outcome that must hold, its sub-outcomes, the risk to each, and the control that treats it. Every control traces to an outcome.
- State outcomes. Name a mechanism as an example, rated against its outcome and testable with any tool.
- Give each outcome one coherent set of controls, within the requested scope.
- Ground designs in real use (who sees the result, where, at what size, for what occasion) and trends in more than the current trend.

## 2. Ask first

- Offer a quick read-only look at the material first, and ground your recommendation in what you saw.
- Before changing anything, learn what the person wants: style, how the subject really was (what a file cannot show), constraints, preferences and destination. Each recipe's intake gives prompt starters.
- Asked "what would you do?", describe the plan and wait.
- Decisions of taste, selection and publishing belong to the person. Offer a recommendation and a sample.
- Edits work on the person's own material. Generated or replaced content (for example AI image generation) needs their explicit request and is labelled in the result.

## 3. Files are safe by construction

- **Sources stay untouched.** Work on copies. Fingerprint every source before work and verify at the end (for example a SHA-256 manifest), and report the result.
- **Each version goes to a new, clearly named location**, so earlier outputs survive for comparison. Overwriting needs the person's request.
- **Deleting needs explicit consent**, intermediates included. Set rejects aside, labelled, and list what is safe to remove.
- Look at a target before writing to it or removing it. Keep copies, scratch files and scripts apart from sources and deliverables, and label working folders.
- Enforce by structure: a tool that only sees copies keeps originals safe.

## 4. Test first, like a cook tasting before serving

Every kitchen, tool version and ingredient differs, so taste a small portion before cooking the batch.

- **Read the manual first**: vendor documentation, specifications, release notes, the file itself. Treat a search summary as a lead and open the page. When a page blocks an automated fetcher, use another legitimate reader (for example a headless browser).
- **Test the smallest portion that exercises every step**, on copies, and inspect it before the batch. Pick hard cases (each source device, the worst conditions, an unusual item).
- **Trial and error, as a method:**
  1. State the expected result and why.
  2. Change one thing, on a copy; keep the previous result.
  3. Judge the result the way the outcome is judged.
  4. When surprised, find the cause: read the error, read the tool's own data, probe a small grid of settings and fit the response.
  5. Record what you learned in the run's notes or the recipe's references.
- When reading and testing disagree, say so and correct the earlier claim.
- Retry a transient failure once, after a health check. Investigate a repeated failure.

## 5. Measure to get close, judge by eye to finish

- Use measurements to remove systematic error, anchored on references that stay constant across the set (for example a white wall in photos, a reference tone in audio).
- Prefer one fixed setting per source and situation, from the set's median, over automatic settings that drift.
- Judge perceptual qualities (contrast, expression, timing, whether an item tells the story) side by side, at the size or volume the audience will experience. The outcome is the look or sound that matches.
- Put the person's judgement at checkpoints: samples before the batch, side-by-side sets before final export.

## 6. Privacy and consent travel with the work

- Shared deliverables carry only the metadata the person chooses to share. For example: remove device serials and location, keep date and model, and verify the content is unchanged.
- This public repository receives only generic methods and synthetic or consented examples. Never add people's photos or recordings, names, places, event details, file paths, device identifiers, credentials or tokens.
- Publishing, pushing, posting and sharing need the person's go-ahead.

## 7. One canonical source, linked for every harness

- Each file has one canonical home. Harness locations link to it; edit the canonical file.
- Layout: `recipes/<recipe>/` is the recipe (a Pi-compatible package); its method is `recipes/<recipe>/skills/<skill>/SKILL.md` (an Agent Skill). `AGENTS.md` holds these rules.
- `scripts/sync-harness-links.sh` creates the links (for example `CLAUDE.md`, `.claude/skills/<skill>`, `.agents/skills/<skill>`). Add a harness by adding a link. Run the script after adding or renaming a recipe or skill.
- One exception: a skill can be installed alone (for example uploaded to an app), so each `SKILL.md` carries a short copy of the rules that protect files and people. Keep the two consistent.
- Repository-level text stays general to all creative work. Work-specific detail lives in its recipe, so new recipes add files and leave shared text unchanged.

## 8. Write for every reader

- Readers are technical and non-technical: designers, photographers, musicians and other creatives as well as developers. Everything a person reads serves both.
- **Lead with a plain-English summary**: what it is or what changed, why it matters, what the reader does. Technical detail follows, clearly separated. Pull requests use `.github/pull_request_template.md`: Summary, What changes (a Scope | Before | After | Reason table when useful), Verification & review, then collapsed details for future work.
- **Write dense and affirmative**: state what is and what to do, once. Use negative wording only for constraints and prohibitions. Choose the simplest form that keeps the meaning: short sentences, one idea per bullet, common words.
- Explain a necessary technical term briefly the first time, or link to it. Prefer the reader's words (photos, folders, the app) to the tool's (paths, flags, APIs).
- **Artifacts speak to their public readers.** Anything meant for the person you work with (suggestions, questions, commands for them to run, a proposed merge description) goes in the conversation, never in pull requests, commits or files.
- **Write in the author's voice.** Published text speaks as the human contributor to readers and reviewers ("this adds", "to try it, open"). Present open choices as the author's plan or as options for reviewers.
- **Credit the human author only.** Never add "generated with" lines, AI co-author trailers, badges or similar credits to commits, pull requests, issues, docs or outputs. Name a tool where it is content (for example "tested with Photoshop", or install steps for an app).

## 9. Review and simplify before anyone else reads it

People and agents both follow recipes, so every change is reviewed and simplified by its author before it is proposed.

- **Before opening or updating a pull request**, run a correctness review (bugs, safety against sections 3 and 6, conflicts with the recipe's outcomes) and a simplification review (duplication, complexity, wasted work, fixes at the wrong depth). Examples: `/code-review` and `/simplify` in Claude Code, another harness's review features, or a manual pass against this list.
- **Inventory first, then fix.** Run the reviews as a dry run, list the findings, fix the real ones, and record each skip with its reason.
- **Prove the fixes.** Re-run the tests for what changed, including safety refusals, and confirm earlier results still reproduce. `scripts/check.sh` defines passing; CI runs it on every pull request (see `docs/testing-a-recipe.md`).
- **Report the review** in the pull request: found, fixed, skipped and why, in plain English first.
- **Merge by squash, titled as a Conventional Commit.** Each pull request becomes one commit on `main` named by its title, for example `feat(<recipe>): …` for new or changed behaviour, `fix: …`, `docs: …`, with `!` after the type for a breaking change (CI checks the form). Suggest to the person, in the conversation, an extended description that summarises the diff by area (recipes, scripts, docs, repository rules) with the files or folders touched.
- **Versions come from those titles.** A release tool (here Release Please) reads them, versions each recipe and keeps a release pull request open; merging it tags each released recipe and publishes one ZIP per skill. Versions change only through it.

## 10. Report what is true

- Report what was checked and how, what was left unchecked, and what failed. State verified facts plainly and mark inferences.
- State the exact scope tested (operating system, application versions, hardware), and list untested scope as untested.
- Close substantial work with a short self-assessment: what you left unread or unverified, any claim without provenance, and whether another perspective would change the conclusion. Each "yes" is work still owed.
