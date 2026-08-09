import { Check, Loader2 } from "lucide-react";
import { PIPELINE_STAGES } from "../../utils/constants";

export default function StageList({ currentStage, failed }) {
  const currentIndex = PIPELINE_STAGES.findIndex((s) => s.key === currentStage);

  return (
    <ol className="flex flex-col gap-1">
      {PIPELINE_STAGES.map((stage, index) => {
        const isDone = currentIndex > index || (currentStage === "completed" && !failed);
        const isCurrent = index === currentIndex && !isDone;

        return (
          <li
            key={stage.key}
            className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors ${
              isCurrent ? "bg-surface-2 text-text" : "text-text-dim"
            }`}
          >
            <span className="flex h-5 w-5 items-center justify-center">
              {isDone ? (
                <Check className="h-4 w-4 text-mint" />
              ) : isCurrent ? (
                <Loader2 className="h-4 w-4 animate-spin text-amber" />
              ) : (
                <span className="h-1.5 w-1.5 rounded-full bg-border" />
              )}
            </span>
            {stage.label}
          </li>
        );
      })}
    </ol>
  );
}
