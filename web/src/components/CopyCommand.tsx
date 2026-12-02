"use client";

import { useState } from "react";

interface CopyCommandProps {
  command: string;
}

export function CopyCommand({ command }: CopyCommandProps) {
  const [copied, setCopied] = useState(false);

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(command);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  }

  return (
    <div className="inline-flex items-center gap-3 rounded-lg border border-zinc-800 bg-zinc-900/90 px-4 py-2.5 font-mono text-sm text-zinc-100">
      <span className="select-none text-emerald-400">$</span>
      <code className="select-all text-zinc-100">{command}</code>
      <button
        type="button"
        onClick={handleCopy}
        className="ml-1 rounded border border-zinc-700 bg-zinc-800 px-2.5 py-1 text-xs font-medium text-zinc-300 transition hover:border-zinc-600 hover:bg-zinc-700 hover:text-white"
        aria-label="Copy install command"
      >
        {copied ? "Copied" : "Copy"}
      </button>
    </div>
  );
}
