// Entrypoint for the Friday 4 December 2026 broadsheet entry.
// paint.py draws the artwork procedurally and stores it beside this
// file as entry.png. At run time this program copies those exact
// bytes into the harness output directory, so repeated runs always
// produce byte-identical output.
import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const broadsheetDir = dirname(fileURLToPath(import.meta.url));
const storedArtwork = join(broadsheetDir, "entry.png");
const outputDir = process.env.OUTPUT_DIR ?? "/output";
const outputArtwork = join(outputDir, "entry.png");

if (!existsSync(storedArtwork)) {
  throw new Error("stored broadsheet artwork is missing beside main.ts");
}
mkdirSync(outputDir, { recursive: true });
copyFileSync(storedArtwork, outputArtwork);
const writtenBytes = statSync(outputArtwork).size;
console.log("broadsheet written to " + outputArtwork + " (" + writtenBytes + " bytes)");
