# Recipes for creative works

## What this is, in plain English

This is a small cookbook for AI assistants that help with creative work. Each recipe is a written method that an assistant such as Claude or Codex reads and follows, the way a cook follows a recipe.

The first recipe edits a set of photos, for example from an event, into a consistent set you can share. What makes it different from "just ask the AI to edit my photos":

- **It asks you first.** What style you want, what the place and the light were really like (things a camera can get wrong), what matters most, and where the photos will be shown.
- **It never touches your originals.** It works on copies, and proves at the end that your originals are unchanged.
- **It tastes before it cooks.** It tries a few photos first, shows you samples, and only edits the rest after you approve.
- **It keeps you in charge.** You see the selection, the look and each new version side by side. New versions go to new folders, and nothing is deleted unless you say so.
- **It explains what it checked** and what it did not.

You don't need to know how to code. You need an AI app that supports **skills** (Claude or Codex, for example), and, for editing on your own computer, the app's mode that can work with your files.

## Recipes

| Recipe | What it does | Tested on |
|---|---|---|
| [Photo set editing](recipes/photo-set-editing/skills/photo-set-editing/SKILL.md) | Turns a set of photos into a consistent, shareable set that tells its story, without touching the originals. Worked example: event photos from two cameras, edited through Photoshop and Camera Raw. | Windows 11, Photoshop 2027, Camera Raw 19, run from WSL |

## How to use it

Menus change between app versions, so **read the app's current help page first** (linked below) and follow it if it differs from these steps.

### With the Claude app

Help page: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

1. Turn on **Code execution and file creation** (in the newer layout: **Create and edit files**) under **Settings > Capabilities**. On Team and Enterprise plans, an owner may need to allow skills first.
2. Get the skill as a ZIP: open this repository's **Releases** page and download `photo-set-editing.zip` from the latest release. (No release yet? Click **Code > Download ZIP**, unzip it, find the folder `recipes/photo-set-editing/skills/photo-set-editing`, and compress **that folder** into a ZIP: the ZIP must contain the folder, not just the files inside it.)
3. Go to **Customize > Skills**, click **+**, then **Create skill > Upload a skill**, and choose your ZIP. Make sure it is switched on.
4. Start a chat and say what you want, for example: *"Can you edit my event photos into shareable JPEGs?"* The recipe starts by asking its questions.

Good to know: in a Claude chat, the work happens in Claude's online workspace, so it can handle photos you upload, but it cannot operate apps installed on your computer (such as Photoshop). To edit a folder on your computer with your own apps, use **Claude Code** (in the Claude desktop app or the terminal). Skills you turn on in the Claude app also load in Claude Code when you sign in with the same account; see [the skills help page](https://support.claude.com/en/articles/12512180-use-skills-in-claude) and the [Claude Code skills docs](https://code.claude.com/docs/en/skills).

### With Codex (in the ChatGPT desktop app)

Help page: [Build skills](https://developers.openai.com/codex/skills).

1. Open Codex and start a project on the folder that holds your photos (or on a copy of it).
2. Ask Codex to install the skill with its built-in installer, for example:
   *"$skill-installer install the skill at https://github.com/cyharyanto/recipe-creative-works/tree/main/recipes/photo-set-editing/skills/photo-set-editing"*
   Codex usually picks up new skills automatically; if not, restart it. The **Skills** item in the sidebar shows what is installed.
3. Say what you want, for example: *"Edit the photos in this folder into a shareable set."* You can also mention the skill directly with `$photo-set-editing`.

### Tips for a good result

- Answer the intake questions in your own words; the more you say about how the scene really looked, the better the result.
- Look at the samples on the screen or device your audience will use.
- Keep your originals backed up anyway. The recipe never changes them, but a backup is good practice.

## For technical users

### Layout

One canonical layout; every harness reaches it through links, never copies.

```
AGENTS.md                         # the working discipline (canonical)
CLAUDE.md -> AGENTS.md            # link for harnesses that read CLAUDE.md
recipes/<recipe>/                 # a recipe: also a Pi recipe package (pi.recipes)
  package.json                    # "pi" block: agents and skills
  SYSTEM.md                       # rules that hold on every run
  agents/agent.yaml               # the default agent
  skills/<skill>/SKILL.md         # the method, as an Agent Skill (agentskills.io)
  skills/<skill>/references/      # prompt starters, worked examples, tool notes
  skills/<skill>/scripts/         # example helpers
  skills/<skill>/assets/          # templates
  judges/*.yaml                   # rubrics for meaning-dependent checks
  tests/                          # unit tests for the recipe's scripts
.claude/skills/<skill> -> recipes/<recipe>/skills/<skill>
.agents/skills/<skill> -> recipes/<recipe>/skills/<skill>
```

`scripts/sync-harness-links.sh` regenerates the links; `--check` reports problems without changing anything. `scripts/check.sh` runs every check (links, skill and package validation, unit tests, hygiene); CI runs it on every pull request. Repository tools that need Node (Pi validation, the live check) live in `tools/`. See [docs/testing-a-recipe.md](docs/testing-a-recipe.md).

### Harnesses

Clone the repository (on Windows, enable symlinks in Git before cloning: `git config --global core.symlinks true`, or use WSL). Then, for example:

| Harness | One way to use it |
|---|---|
| Claude Code | Open the repository: skills are found in `.claude/skills/`. Or link a skill into your project's or user's `.claude/skills/`. |
| Codex | Open the repository: project skills are found in `.agents/skills/` (symlinked skill folders are supported). Or link a skill into `~/.agents/skills/`. |
| Pi | `pi --recipe recipes/<recipe>` runs the recipe as an agent (needs `pi install npm:@introspection-ai/recipes`), or use the skill from `.agents/skills/`. |
| Cursor and others | Point the agent at `AGENTS.md` and the skill's `SKILL.md`, or link the skill folder where your harness looks for Agent Skills. |

Skill locations change between versions; check your harness's current documentation.

## Safety

- A recipe can contain scripts. Read a recipe before running it, as you would any script.
- The recipes never modify source files and never delete without consent; if an assistant tries, stop it and open an issue.

## Contributing

Pull requests and forks are welcome. **High priority:** recipes and worked examples that run in a **native Windows** or **macOS** environment (without WSL), for example driving Photoshop on macOS, or using other editors such as Lightroom Classic, Capture One, Affinity Photo or darktable. Test reports from other setups are valuable too. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[Apache License 2.0](LICENSE).
