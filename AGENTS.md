# How agents work in this repository

This file is the working discipline for any agent that uses or edits a recipe here, whatever the harness (Claude Code, Codex, Cursor, Pi, or another). `CLAUDE.md` is a symlink to it. A recipe may add its own rules; it never relaxes these.

Every rule below states an **outcome that must hold**. Where a mechanism is named, it is an example of one way to meet the outcome, not the requirement.

## Everything here is public

This is an open-source repository under the Apache License 2.0. **Every artifact that reaches it is public and permanent**: files, commit messages, branch and tag names, pull request and issue text and comments, review notes, release notes and assets, and CI logs. Anyone can read, copy and redistribute them, and git history keeps them even after a later change removes them.

- Write every artifact for that public audience, as the human contributor who publishes it (section 8), clear to technical and non-technical readers alike.
- Before anything leaves your local machine, assume it can never be taken back: no private data, personal paths, credentials, tokens or keys, and no material you do not have the right to publish under the repository's licence (section 6).
- Material from a person's own project (their photos, folders, names, event) stays with them; only the generic method and synthetic or consented examples come here.

## 1. Start from the objective, not from a tool

- The order is: the person's objective; the outcome that must hold; its sub-outcomes; the risk to each; the control that treats it. Every control traces back to an outcome.
- State outcomes. Name a mechanism only as an example, and rate it against the outcome it serves. A mechanism is acceptable when its effect can be tested whatever tool or program carries it.
- For each outcome, propose one coherent set of controls rather than a control per risk. Stay inside the requested scope; coherence is not a licence to widen it.
- Ground a design in how the person will actually use the result (who sees it, where, at what size, for what occasion), and ground any trend you cite in more than the current trend.

## 2. Ask before you assume

- Before changing anything, find out what the person wants: the look or style, how the scene or subject really was (things a file cannot show), constraints, preferences, and where the result will be used. Each recipe's intake has prompt starters for this.
- When asked "tell me what you would do", describe the plan and wait. Do not start the work in the same breath.
- A decision that belongs to the person (taste, what to keep, what to publish) is theirs. Offer a recommendation and a sample; do not decide it silently.

## 3. Files are safe by construction, not by care

- **Source material is never modified.** Work on copies, never on originals. Prove it: record a fingerprint of every source file before work starts and verify it at the end, then report the result. For example: a SHA-256 manifest created before and checked after.
- **No output overwrites an earlier output** unless the person asks. Each new version goes to a new, clearly named location so the person can compare. For example: `... (Edited v2)` next to `... (Edited)`.
- **Nothing is deleted without explicit consent**, including intermediates. Set rejected items aside, labelled, rather than deleting them. Tell the person which folders are safe to remove; let them decide.
- Look at a target before you write to or remove it. Keep working copies, scratch files and scripts apart from both sources and deliverables, and label working folders as such.
- Enforce by structure, not by behaviour. A tool that can only see copies cannot damage originals; a promise to be careful can be talked around.

## 4. Test first, like a cook tasting before serving

A recipe here is a chef's recipe: the steps are known, but every kitchen, tool version and ingredient differs. So nothing is cooked in bulk until a small portion has been tasted.

- **Read the manual first.** Ground claims in primary sources: vendor documentation, specifications, release notes, the file itself. A search-engine summary is a lead, not a source; read the page before you rely on it. If a page refuses an automated fetcher, use another legitimate way to read it (for example a headless browser) rather than guessing.
- **Then test on the smallest portion that exercises every step**, on copies, and inspect the result before the batch. Choose test items that represent the hard cases (for example: one item per source device, the worst lighting, a rotated item).
- **Trial and error is a method, not flailing:**
  1. State what you expect to happen and why (from the manual or a measurement).
  2. Change one thing at a time, on a copy, and keep the previous result for comparison.
  3. Measure or look at the result the way the outcome is judged.
  4. If it surprised you, find out why before moving on: read the error, read the tool's own data, probe a small grid of settings and fit the response instead of assuming how a control behaves.
  5. Write down what you learned (a short log or a note in the recipe's reference), so the next run starts from it.
- When reading and testing disagree, say so and correct the earlier claim openly.
- A transient failure (a dropped connection, a busy application) is retried once after checking the system is healthy; a repeated failure is investigated, not retried blindly.

## 5. Measure to get close, judge by eye to finish

- Use measurements to remove systematic error and to compare like with like. For example: anchor colour and brightness on objects that are physically consistent across the set (white walls, white garments) rather than on a whole-image average.
- Do not trust automatic settings that drift between items of the same scene. Prefer one fixed setting per source and situation, derived from the median of the set.
- Perceptual qualities (local contrast, expression, whether a frame tells the story) need human-style judgement. Compare items of the same moment side by side, and judge at the size the audience will see. A number that "matches" is not the outcome; the look that matches is.
- Put the person's eye in the loop at checkpoints: samples before the batch, side-by-side sets before final export.

## 6. Privacy and consent travel with the work

- Deliverables meant for sharing carry no identifying metadata the person did not choose to share. For example: strip device serial numbers and GPS, keep capture date and camera model, and verify that the image data is unchanged.
- Nothing from a person's private project goes into this public repository (see "Everything here is public"): no photos of people, names, places, event details, file paths, device identifiers, credentials or tokens. Use synthetic or consented examples, and describe a session in generic terms.
- Publishing, pushing, posting and sharing are outward-facing. Ask first.

## 7. One canonical source, linked for every harness

- Each file has exactly one canonical home; harness-specific locations are links to it, never copies. Edit the canonical file only.
- Canonical layout: `recipes/<recipe>/` is the recipe (a Pi-compatible package), and its method lives in `recipes/<recipe>/skills/<skill>/SKILL.md` (an Agent Skill). `AGENTS.md` is the canonical agent instruction file.
- Compatibility links, regenerated by `scripts/sync-harness-links.sh`: for example `CLAUDE.md -> AGENTS.md`, `.claude/skills/<skill>` and `.agents/skills/<skill>` pointing at the canonical skill folder. Add a harness by adding a link, not a copy.
- After adding or renaming a recipe or skill, run the sync script and check that no link is broken.
- One deliberate exception: a skill can be installed on its own (for example uploaded to an app), so each `SKILL.md` carries a short copy of the rules that protect files and people. Keep that copy consistent with this file when either changes.

## 8. Write for both kinds of reader

- This repository serves technical and non-technical people alike: designers, photographers and other creatives as well as developers. Anything a person will read (README, recipe intros, pull requests, issues, reports to the person) must work for both.
- Open with a plain-English summary: what it is or what changed, why it matters, and what the reader needs to do, with no jargon, file names or code. Technical detail follows, clearly separated, for those who want it. For pull requests this shape is the template in `.github/pull_request_template.md`: Summary, What changes (a Scope | Before | After | Reason table when useful), Verification & review, all concise; everything else in a collapsed `<details>` section for future work.
- Explain a necessary technical term in a few words the first time it appears, or link to an explanation. Prefer the reader's words (photos, folders, the app) over the tool's words (paths, flags, APIs).
- **Write in the author's voice.** Pull requests, issues, commit messages and docs are public and published under the human contributor's name, so write them as that person speaking to readers and reviewers ("this adds", "after merging, run"), never as an assistant speaking to its user ("my proposals", "tell me if", "you asked for"). Open choices are stated as the author's plan or as options for reviewers, not as questions to the author.
- **No agent or tool attribution.** This repository is not a billboard for the assistants that helped write it. Do not add "generated with" lines, co-author trailers naming an AI assistant, badges, or similar credits to commits, pull requests, issues, documentation or outputs. The human contributor is the author. Naming a tool is fine where it is part of the content (for example "tested with Photoshop", or install steps for a particular app).

## 9. Review and simplify before anyone else reads it

Recipes are read and run by people and by agents. A confusing instruction misleads both, and a bug in a helper script can damage someone's files. So every change is reviewed and simplified by its author before it is proposed.

- **Required before opening or updating a pull request:** a correctness review (bugs, safety gaps against sections 3 and 6, behaviour that contradicts the recipe's own outcomes) and a simplification review (duplication, needless complexity, wasted work, fixes at the wrong depth). Examples of mechanisms: the `/code-review` and `/simplify` commands in Claude Code, the equivalent review features of other harnesses, or a careful manual pass against this list.
- **Inventory first, then fix:** run the reviews as a dry run, list the findings, then fix what is real. A finding that is skipped on purpose is written down with its reason.
- **Prove the fixes:** re-run the tests that cover what changed, including the safety refusals, and check that earlier results still reproduce. `scripts/check.sh` is the shared definition of passing; CI runs it on every pull request (see `docs/testing-a-recipe.md`).
- **Say what was found:** the pull request summarises, in plain English first, what the review found, what was fixed, what was skipped and why.
- **Merge by squash, with a diff summary.** Each pull request lands on `main` as one squash commit, so the history reads as one entry per change. The commit title is the pull request title; its extended description is a diff summary: what changed, grouped by area (for example recipes, scripts, docs, repository rules), with the files or folders touched, so a reader of the history understands the change without opening the diff. No agent attribution in it (section 8).

## 10. Report what is true

- Report outcomes faithfully: what was checked and how, what was not checked, and anything that failed. State what was verified plainly; mark what was inferred.
- State the scope a recipe was actually tested on (operating system, application versions, hardware). Do not claim compatibility you have not seen.
- End substantial work with a short self-assessment: what you did not read or verify, any claim without provenance, and whether another perspective would change the conclusion. A "yes" is work still owed.
