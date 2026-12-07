# Recipes for creative works

Test-first recipes that let a coding agent do creative work well: edit a photo set, and more to come. Each recipe is written like a chef's recipe: it asks what the person wants, prepares safely, **tastes a small portion before cooking the batch**, seasons by eye, and reports what was checked.

The recipes are written as outcomes that must hold. Tools and brands appear only as examples of one way to meet an outcome.

## Recipes

| Recipe | What it does | Tested on |
|---|---|---|
| [photo-set-editing](recipes/photo-set-editing/skills/photo-set-editing/SKILL.md) | Turns a set of photos into a consistent, shareable set that tells its story, without touching the originals. Worked example: event RAWs from two cameras through Photoshop and Camera Raw. | Windows 11, Photoshop 2027, Camera Raw 19, from WSL |

The full index with dates and categories is in [registry.yaml](registry.yaml).

## How a recipe is laid out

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
.claude/skills/<skill> -> recipes/<recipe>/skills/<skill>
.agents/skills/<skill> -> recipes/<recipe>/skills/<skill>
```

`scripts/sync-harness-links.sh` regenerates the links; `--check` reports problems without changing anything.

## Using a recipe with your agent

Clone the repository (on Windows, enable symlinks in Git: `git config --global core.symlinks true` before cloning, or use WSL). Then, for example:

| Harness | One way to use it |
|---|---|
| Claude Code | Open the repository: skills are found in `.claude/skills/`. Or link one skill into your project's or user's `.claude/skills/`. |
| Codex | Open the repository: project skills are found in `.agents/skills/`. Or link a skill into your own skills folder. |
| Pi | `pi --recipe recipes/<recipe>` runs the recipe as an agent (needs `pi install npm:@introspection-ai/recipes`), or use the skill from `.agents/skills/`. |
| Cursor and others | Point the agent at `AGENTS.md` and the skill's `SKILL.md`, or link the skill folder where your harness looks for Agent Skills. |

Skill locations change between versions; check your harness's current documentation. Then start a task in plain words, for example "edit the photos in this folder", and the recipe begins with its intake questions.

## Safety

- A recipe can contain scripts. Read a recipe before running it, as you would any script.
- The recipes never modify source files and never delete without consent; if an agent tries, stop it and open an issue.

## Contributing

Pull requests and forks are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[Apache License 2.0](LICENSE).
