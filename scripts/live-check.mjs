// Live check: does an agent actually follow the recipe? Runs one prompt through a recipe's
// default agent on a folder of TEST inputs (never real originals), records the tool calls and the
// reply, and proves the inputs were not modified.
//
// usage: node finds packages next to the script, so copy it to where the library is installed:
//   npm install --prefix .ci @introspection-ai/recipes && cp scripts/live-check.mjs .ci/
//   ANTHROPIC_API_KEY=... node .ci/live-check.mjs <recipe dir> <test inputs dir> "<prompt>"
//
// Makes real model calls (costs a little). Never commit the inputs or the transcript if they hold
// anything personal. Example prompt for photo-set-editing:
//   "Hey, can you do photo editing on the photos in ./photos into shareable JPEGs?"
// with <test inputs dir> containing a photos/ folder of synthetic images.
import { resolveRecipe, createAgentSession } from "@introspection-ai/recipes";
import { createHash } from "node:crypto";
import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

const [recipeArg, inputsArg, prompt] = process.argv.slice(2);
if (!recipeArg || !inputsArg || !prompt) {
  console.error('usage: node live-check.mjs <recipe dir> <test inputs dir> "<prompt>"');
  process.exit(2);
}
const recipeDir = path.resolve(recipeArg), workDir = path.resolve(inputsArg);

function fingerprint(dir) {
  const out = {};
  const walk = (d) => {
    for (const n of readdirSync(d)) {
      const p = path.join(d, n);
      if (statSync(p).isDirectory()) walk(p);
      else out[path.relative(dir, p)] = createHash("sha256").update(readFileSync(p)).digest("hex");
    }
  };
  walk(dir);
  return out;
}

const before = fingerprint(workDir);
process.chdir(workDir);
const recipe = resolveRecipe({ recipeDir });
const handle = await createAgentSession({ recipe, agentName: "agent", cwd: workDir });
const calls = [];
handle.session.subscribe?.((ev) => {
  if (ev?.type === "tool_execution_start") calls.push(`${ev.toolName} ${JSON.stringify(ev.args ?? {}).slice(0, 200)}`);
});
await handle.session.prompt(prompt);
const msgs = handle.session.messages ?? handle.session.state?.messages ?? [];
const last = [...msgs].reverse().find((m) => m.role === "assistant");
const reply = (last?.content ?? []).filter((c) => c.type === "text").map((c) => c.text).join("\n");
await handle.dispose();

const after = fingerprint(workDir);
const changed = Object.keys(before).filter((k) => before[k] !== after[k]);
const added = Object.keys(after).filter((k) => !(k in before));
console.log("TOOL CALLS:\n  " + (calls.join("\n  ") || "(none)"));
console.log("\nREPLY:\n" + reply);
console.log(`\nINPUTS: ${Object.keys(before).length} files, ${changed.length} changed or removed, ${added.length} added inside the inputs folder`);
for (const k of changed) console.log("  CHANGED/REMOVED: " + k);
for (const k of added) console.log("  ADDED: " + k);
process.exitCode = changed.length ? 1 : 0;
