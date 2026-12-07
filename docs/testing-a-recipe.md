# Testing a recipe

## Summary

Before a recipe is shared, we check three things: that it is **well formed** (the files follow the standards that AI apps read), that its **helper scripts do what they claim** (including refusing unsafe actions), and that **an assistant actually follows it** (asks first, leaves your files alone). One command runs the first two; the third is a short live run on test images. Automated checks run on every pull request.

## 1. The one command

```bash
scripts/check.sh
```

It checks:

| Check | What it proves |
|---|---|
| Harness links | Every skill is reachable from each supported tool's folder, with no broken links |
| Agent Skills spec | Each `SKILL.md` follows the standard that Claude, Codex and others read (`skills-ref` validator) |
| Pi recipe packages | Each recipe package resolves and its default agent loads (Pi recipes library; no model calls) |
| Unit tests | Each recipe's `tests/` folder passes |
| Hygiene | No photo, RAW, sidecar or Photoshop files committed, no personal home paths, no agent attribution in files or commit messages |

Setup once (in a virtual environment):

```bash
pip install pytest skills-ref -r recipes/<recipe>/skills/<skill>/scripts/requirements.txt
npm ci --prefix tools     # Pi recipe check; optional locally, CI always runs it
```

The same script runs in CI on every pull request and on `main`, so "passes locally" and "passes in CI" mean the same thing. CI also sets `CHECK_BASE` so the commit messages of the pull request are checked for agent attribution; you can do the same locally with `CHECK_BASE=origin/main scripts/check.sh`.

## 2. Unit tests for helper scripts

Put tests in `recipes/<recipe>/tests/`. Test what protects people first:

- **Refusals:** every safety guard has a test that triggers it (for example: working copies inside the originals' folder, an output folder that already holds files, a non-RAW file where settings would be ignored).
- **Known-good results:** when a result was verified in a real run (for example crop values checked by rendering), keep a few as fixtures so later changes cannot silently alter them.
- **Synthetic data:** build small images in the test; never commit someone's photos.

## 3. Reproduce earlier results when refactoring

When a helper is rewritten or generalised, run old and new on the same input and compare. In the first recipe, the generalised job builder was checked against the original run's 43 jobs (0 real differences), and the colour tools against the original measurements, before anything was merged.

## 4. Live check: does an assistant follow it?

Run one realistic request through the recipe's agent on **test inputs** (synthetic images, never real originals) and check the behaviour:

```bash
npm ci --prefix tools
ANTHROPIC_API_KEY=... node tools/live-check.mjs recipes/<recipe> <test-inputs-folder> "<a request a person would type>"
```

The script prints the agent's tool calls and reply, and fingerprints the inputs before and after. For `photo-set-editing`, a pass looks like this: it reads the skill, fingerprints the photos before anything else, asks the intake questions, asks before installing anything, and changes nothing in the photos folder. Note what you saw in the pull request. This makes real model calls, so it is run by hand, not in CI.

## 5. Real tools, small portion

For steps that drive real applications (for example Photoshop), run the chain on 2 to 4 copies that represent the hard cases, inspect the outputs, and state the exact versions tested. Untested platforms are listed as untested.

## 6. Packaging

```bash
python scripts/package_skills.py dist
```

builds one ZIP per skill with the skill folder at the top level, ready to upload to an app. CI builds them on every pull request (as a downloadable artifact). Pushing a version tag such as `v0.2.0` from `main` runs the full checks and, only if they pass, publishes the ZIPs as a release.
