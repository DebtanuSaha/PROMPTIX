import { useState } from "react";
import { Copy, Check, AlertTriangle, Loader2 } from "lucide-react";
import { CLIP_STATUS } from "../../utils/constants";

export default function PostCard({ item }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    const fullText = [item.text, item.hashtags?.join(" ")].filter(Boolean).join("\n\n");
    await navigator.clipboard.writeText(fullText);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  if (item.status === "failed") {
    return (
      <div className="flex items-center gap-2 rounded-lg border border-danger/40 bg-danger/5 p-4 text-sm text-danger">
        <AlertTriangle className="h-4 w-4 shrink-0" />
        Generation failed{item.error_message ? `: ${item.error_message}` : ""}
      </div>
    );
  }

  if (item.status !== CLIP_STATUS.READY) {
    return (
      <div className="flex items-center gap-2 rounded-lg border border-border bg-surface p-4 text-sm text-text-dim">
        <Loader2 className="h-4 w-4 animate-spin text-amber" />
        Writing…
      </div>
    );
  }

  return (
    <div className="rounded-lg border border-border bg-surface p-4">
      <p className="whitespace-pre-wrap text-sm leading-relaxed">{item.text}</p>
      {item.hashtags?.length > 0 && (
        <p className="mt-3 text-sm text-mint">{item.hashtags.join(" ")}</p>
      )}
      <button
        onClick={handleCopy}
        className="mt-4 flex items-center gap-1.5 rounded-md border border-border px-3 py-1.5 text-xs text-text-dim transition-colors hover:border-mint hover:text-mint"
      >
        {copied ? <Check className="h-3.5 w-3.5" /> : <Copy className="h-3.5 w-3.5" />}
        {copied ? "Copied" : "Copy text"}
      </button>
    </div>
  );
}
