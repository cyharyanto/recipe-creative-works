// Validate recipe packages with the Pi recipes library: resolve each package and select its
// default agent. Node finds packages next to the script, so copy it to where the library is installed:
//   npm install --prefix .ci @introspection-ai/recipes
//   cp scripts/validate-pi.mjs .ci/ && (cd .ci && node validate-pi.mjs ../recipes/*/)
// Makes no model calls and needs no credentials.
import { resolveRecipe } from "@introspection-ai/recipes";
import path from "node:path";

let failed = false;
for (const dir of process.argv.slice(2)) {
  const recipeDir = path.resolve(dir);
  try {
    const recipe = resolveRecipe({ recipeDir });
    const names = [...recipe.agents.keys()];
    const agent = recipe.selectAgent(names.includes("agent") ? "agent" : names[0]);
    const def = agent.definition;
    console.log(`OK ${recipe.manifest.name}: agent "${def.name}", model ${def.model?.name}, ` +
      `tools [${def.tools.join(", ")}], skills [${def.skills.join(", ")}]`);
  } catch (e) {
    failed = true;
    console.log(`FAIL ${recipeDir}: ${e?.message ?? e}`);
  }
}
process.exitCode = failed ? 1 : 0;
