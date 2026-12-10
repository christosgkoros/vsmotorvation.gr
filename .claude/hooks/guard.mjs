#!/usr/bin/env node
// PreToolUse guard: blocks risky shell commands and edits to real secret files.
// Exit code 2 blocks the tool call and shows stderr to the agent.
import { readFileSync } from "node:fs";

const input = JSON.parse(readFileSync(0, "utf8") || "{}");
const tool = input.tool_name ?? "";
const args = input.tool_input ?? {};

function block(reason) {
  process.stderr.write(`Blocked by .claude/hooks/guard.mjs: ${reason}\n`);
  process.exit(2);
}

const isSecretFile = (p = "") => /(^|\/)\.env(\.[^/]*)?$/.test(p) && !p.endsWith(".env.example");

if (tool === "Bash") {
  const cmd = String(args.command ?? "");
  const rules = [
    [/git\s+push\b[^\n]*(\s--force\b|\s-f\b|\s--force-with-lease\b)/, "force-push is not allowed"],
    [
      /git\s+push\b[^\n]*\s(origin\s+)?(HEAD:)?(main|master)\b/,
      "push to a branch and open a PR instead of pushing to main",
    ],
    [/--no-verify\b/, "skipping git hooks is not allowed"],
    [
      /\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?\s+(\/|~|\$HOME|\.\.)(\s|$|\/)/,
      "recursive delete outside the project",
    ],
    [
      /\bgit\s+clean\s+-[a-zA-Z]*f[a-zA-Z]*d|\bgit\s+clean\s+-[a-zA-Z]*d[a-zA-Z]*f/,
      "git clean -fd deletes untracked work",
    ],
    [
      /(cat|less|more|head|tail|cp|mv|source|\.)\s+[^\n|;&]*\.env(\.local|\.production|\.development)?(\s|$)/,
      "reading real .env files is not allowed",
    ],
  ];
  for (const [pattern, reason] of rules) if (pattern.test(cmd)) block(reason);
}

if (["Edit", "Write", "MultiEdit", "NotebookEdit", "Read"].includes(tool)) {
  const p = String(args.file_path ?? args.notebook_path ?? "");
  if (isSecretFile(p)) block(`${p} holds real secrets; use .env.example for documentation`);
}

process.exit(0);
