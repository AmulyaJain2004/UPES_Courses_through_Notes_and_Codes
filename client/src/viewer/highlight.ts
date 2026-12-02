import highlighter from "highlight.js/lib/core";
import bash from "highlight.js/lib/languages/bash";
import c from "highlight.js/lib/languages/c";
import cpp from "highlight.js/lib/languages/cpp";
import css from "highlight.js/lib/languages/css";
import java from "highlight.js/lib/languages/java";
import javascript from "highlight.js/lib/languages/javascript";
import json from "highlight.js/lib/languages/json";
import plaintext from "highlight.js/lib/languages/plaintext";
import python from "highlight.js/lib/languages/python";
import r from "highlight.js/lib/languages/r";
import sql from "highlight.js/lib/languages/sql";
import typescript from "highlight.js/lib/languages/typescript";
import xml from "highlight.js/lib/languages/xml";
import yaml from "highlight.js/lib/languages/yaml";

/** Only the languages that appear in the repository, to keep the viewer bundle small. */
const LANGUAGES = { bash, c, cpp, css, java, javascript, json, plaintext, python, r, sql, typescript, xml, yaml };
for (const [name, definition] of Object.entries(LANGUAGES)) highlighter.registerLanguage(name, definition);

const LANGUAGE_BY_EXTENSION: Record<string, keyof typeof LANGUAGES> = {
  py: "python",
  java: "java",
  c: "c",
  h: "cpp",
  cpp: "cpp",
  cc: "cpp",
  hpp: "cpp",
  ino: "cpp",
  js: "javascript",
  jsx: "javascript",
  ts: "typescript",
  tsx: "typescript",
  sql: "sql",
  sh: "bash",
  bash: "bash",
  r: "r",
  json: "json",
  xml: "xml",
  html: "xml",
  css: "css",
  yml: "yaml",
  yaml: "yaml",
};

export function languageForExtension(extension: string): string {
  return LANGUAGE_BY_EXTENSION[extension] ?? "plaintext";
}

/** Escaped, highlighted HTML (highlight.js escapes the source before adding spans). */
export function highlightCode(code: string, language: string): string {
  const knownLanguage = highlighter.getLanguage(language) ? language : "plaintext";
  return highlighter.highlight(code, { language: knownLanguage }).value;
}
