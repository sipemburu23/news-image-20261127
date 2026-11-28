// main.ts — copy-only entry point for the make.fun grader.
// Copies the pre-rendered entry.png to $OUTPUT_DIR/entry.png.
// NEVER runs draw.py: the grader runs read-only (uid 65534) and
// draw.py writes into the repo dir, which would fail.
import { copyFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.OUTPUT_DIR || "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
console.log("copied entry.png to", outDir);
