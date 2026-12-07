# Contributing

Pull requests and forks are welcome: a new recipe, a worked example for another tool, a correction, a note from your own test kitchen. If you would rather keep a variant of your own, fork freely.

## High-priority contributions

The first worked example was tested only on Windows with WSL (a Linux layer) driving Photoshop. Contributions that close this gap are especially welcome:

- **Native Windows** (PowerShell or Python on Windows, no WSL) and **macOS** (for example driving Photoshop through AppleScript or UXP, or a Python/JavaScript bridge) versions of the worked example, with the exact app and OS versions you tested.
- Worked examples with **other editors** (for example Lightroom Classic, Capture One, Affinity Photo, darktable, RawTherapee) or with library-only pipelines.
- **Test reports**: run a recipe on your setup and report what worked, what did not, and what you changed. A short issue is enough.

## License

This repository is licensed under the [Apache License 2.0](LICENSE). By submitting a contribution you agree that it is licensed under the same terms (Apache-2.0, section 5), and that you have the right to submit it.

## What a recipe must do

Read [AGENTS.md](AGENTS.md) first; every recipe follows it. In short, a recipe:

1. **States outcomes, not tools.** Each outcome says what must hold; tools and brands appear only as examples of one way to meet it, and the effect must be testable whatever tool is used.
2. **Starts with intake.** It asks the person what they want (style, the reality behind the material that a file cannot show, constraints, preferences, destination) with a prompt starter, then shows a worked example, then asks what work they want, with a second prompt starter.
3. **Tastes before it cooks.** It reads the manual for the tools it relies on, tests the whole chain on a small representative portion of copies, and shows samples before any batch. It explains how to do trial and error on its own subject.
4. **Keeps files safe by construction.** Sources are never modified (proven, for example with fingerprints); outputs never overwrite earlier versions; nothing is deleted without consent.
5. **Has checkpoints** where the person decides: plan, samples, selection, versions, clean-up.
6. **Reports honestly**, including the exact scope it was tested on.
7. **Is reviewed and simplified by its author before anyone else reads it**, because both people and agents follow it.

## Layout and links

- One canonical home per file. A recipe lives in `recipes/<recipe>/` (a Pi recipe package) with its method in `recipes/<recipe>/skills/<skill>/SKILL.md` (an Agent Skill: `name` in lowercase-hyphen form matching the folder, a `description` that says what it does and when to use it, under about 500 lines; details go in `references/`).
- Do not copy a skill into a harness folder. Run `scripts/sync-harness-links.sh` to create the links, and `scripts/sync-harness-links.sh --check` before you open a pull request.
- Add your recipe to [registry.yaml](registry.yaml) and the table in [README.md](README.md).
- Put tests for helper scripts in `recipes/<recipe>/tests/`. See [docs/testing-a-recipe.md](docs/testing-a-recipe.md).

## Pull request description

Use the template that opens with every pull request ([.github/pull_request_template.md](.github/pull_request_template.md)). Write it in your own voice as the author, even when an assistant drafted it. Keep the top short and readable for everyone; put the rest in the collapsible section:

1. **Summary**: plain English, a few sentences.
2. **What changes**: a sentence, or a table of Scope | Before | After | Reason when there are several changes.
3. **Verification & review**: how it was tested and what the self-review found, fixed and skipped.
4. **Details for future work** (collapsed): technical notes, commands and results, skipped findings with reasons, untested scope, follow-ups, and the squash commit's diff summary.

## Merging

Pull requests are merged with **squash merge**: one commit per pull request on `main`.

- Commit title: the pull request title.
- Extended description: a **diff summary**, grouped by area (recipes, scripts, docs, repository rules), naming the files or folders touched and what changed in each, so the history explains itself without opening the diff.
- No agent or tool attribution in the squash commit (see AGENTS.md section 8).

## Releases

Pushing a version tag (for example `v0.2.0`) publishes a release with one ready-to-upload ZIP per skill, built by `scripts/package_skills.py`. Designers download skills from the Releases page.

## Privacy and consent

Everything you submit (files, commit messages, pull request and issue text, release notes) is public and permanent in an open-source repository; git history keeps it even after it is removed. See the "Everything here is public" section of [AGENTS.md](AGENTS.md).


- Never commit material from someone else's private project: no photos or recordings of people without their consent, no names, places, event details, file paths, account names or device serial numbers.
- Describe worked examples in generic terms; use synthetic or consented examples.
- Strip identifying metadata from any example file you add.

## Checklist for a pull request

- [ ] Outcomes stated; tools only as examples
- [ ] Intake prompt starter, worked example, then a "what work" prompt starter
- [ ] Test-first steps, including how to trial and error
- [ ] File safety: originals untouched (and how it is proven), new folder per version, no deletion without consent
- [ ] Tested scope stated (operating system, application versions); untested parts marked as such
- [ ] Scripts run on a small sample; no hard-coded personal paths
- [ ] `scripts/check.sh` passes locally (CI runs the same checks on every pull request)
- [ ] For recipe behaviour changes: a live check on test inputs (see docs/testing-a-recipe.md), noted in the pull request
- [ ] `registry.yaml` and `README.md` updated
- [ ] No private or identifying material
- [ ] Pull request follows the template: Summary, What changes, Verification & review, then collapsed details (see AGENTS.md section 8)
- [ ] Diff summary ready for the squash commit's extended description
- [ ] Self-review done before opening the pull request: a correctness review and a simplification review, run as a dry run first, real findings fixed and re-tested; the pull request says what was found, fixed and skipped (see AGENTS.md section 9)
- [ ] No agent or tool attribution in commits, the pull request or the docs (no "generated with" lines or AI co-author trailers)
