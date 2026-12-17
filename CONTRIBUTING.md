# Contributing

Pull requests and forks are welcome: a new recipe, a worked example for another tool or platform, a correction, or a note from your own test kitchen.

## High priority

- **Native Windows and macOS** versions of existing worked examples, with the exact app and OS versions tested. Each recipe's tested scope is in the [README](README.md) table.
- **Worked examples with other tools** for an existing recipe.
- **Test reports**: run a recipe on your setup and open a "Test report" issue with what worked and what you changed.

## License

The repository uses the [Apache License 2.0](LICENSE). Submitting a contribution licenses it under the same terms (section 5) and confirms you have the right to submit it.

## Rules

[AGENTS.md](AGENTS.md) holds the rules for people and agents alike. Read it first. In short, a recipe:

1. States outcomes; tools appear as examples.
2. Starts with intake (a prompt starter), shows a worked example, then asks what work the person wants (a second prompt starter).
3. Reads the manual, tests a small portion of copies and shows samples before any batch, and explains trial and error for its subject.
4. Keeps sources untouched (proven), writes each version to a new location, and deletes only with consent.
5. Gives the person checkpoints: plan, samples, selection, versions, clean-up.
6. Reports what was tested, on what.

Everything you submit is public and permanent (see "Everything here is public" in AGENTS.md).

## Layout

- A recipe is `recipes/<recipe>/` (a Pi recipe package). Its method is `recipes/<recipe>/skills/<skill>/SKILL.md` (an Agent Skill: `name` in lowercase-hyphen form matching its folder, a `description` of what it does and when to use it, under about 500 lines, details in `references/`).
- Tests for a recipe's scripts go in `recipes/<recipe>/tests/` ([docs/testing-a-recipe.md](docs/testing-a-recipe.md)).
- Run `scripts/sync-harness-links.sh` to link skills for each harness.
- Add the recipe to [registry.yaml](registry.yaml) and the README table.

## Pull requests and releases

- Fill in the template ([.github/pull_request_template.md](.github/pull_request_template.md)) in your own voice.
- Title the pull request as a Conventional Commit, for example `feat(photo-set-editing): look first` or `fix: …`. Pull requests are squash-merged, so the title becomes the commit on `main`.
- Release Please turns those titles into versions and changelogs in a release pull request. Merging it publishes each released recipe with one ready-to-upload ZIP per skill.
- Each recipe has its own version. A new recipe starts at `0.0.0` (in its `package.json`, its `SKILL.md` and `.release-please-manifest.json`) and its first release is `0.1.0`; later `feat` titles raise the middle number and `fix` titles the last.

## Checklist

- [ ] Outcomes stated, tools as examples
- [ ] Intake prompt starter, worked example, "what work" prompt starter
- [ ] Test-first steps, including trial and error
- [ ] Sources untouched (and how it is proven), new location per version, deletion only with consent
- [ ] Tested scope stated; untested scope listed
- [ ] Scripts tried on a small sample
- [ ] `scripts/check.sh` passes (CI runs the same)
- [ ] For behaviour changes: a live check on test inputs, noted in the pull request
- [ ] Correctness and simplification review done (dry run, fixes re-tested, skips recorded)
- [ ] Text dense, affirmative, plain English first, in your voice
- [ ] `registry.yaml` and README updated
- [ ] Only generic or consented material; credit to the human author only
