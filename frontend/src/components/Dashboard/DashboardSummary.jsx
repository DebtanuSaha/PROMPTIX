import { Clock, Film, FileText, Share2 } from "lucide-react";
import StatCard from "./StatCard";
import { formatDuration } from "../../utils/formatters";

export default function DashboardSummary({ video, clipCount, contentCount, transcriptSegmentCount }) {
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
      <StatCard icon={Clock} label="Duration" value={formatDuration(video?.duration_seconds)} />
      <StatCard icon={Film} label="Clips" value={clipCount} accent="text-coral" />
      <StatCard icon={FileText} label="Transcript lines" value={transcriptSegmentCount} />
      <StatCard icon={Share2} label="Posts" value={contentCount} accent="text-mint" />
    </div>
  );
}
