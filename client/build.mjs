// Copies the static maintenance page into dist/, the folder Vercel serves.
import { cpSync, rmSync } from "node:fs";

const SOURCE_DIRECTORY = "public";
const OUTPUT_DIRECTORY = "dist";

rmSync(OUTPUT_DIRECTORY, { recursive: true, force: true });
cpSync(SOURCE_DIRECTORY, OUTPUT_DIRECTORY, { recursive: true });
console.log(`Copied ${SOURCE_DIRECTORY}/ to ${OUTPUT_DIRECTORY}/`);
