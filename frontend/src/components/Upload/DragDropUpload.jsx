import { useCallback, useRef, useState } from "react";
import { UploadCloud, FileVideo } from "lucide-react";
import { formatFileSize } from "../../utils/formatters";

const ACCEPTED_EXTENSIONS = [".mp4", ".mov", ".avi", ".mkv", ".webm"];

export default function DragDropUpload({ onFileSelected, disabled }) {
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const inputRef = useRef(null);

  const handleFiles = useCallback(
    (fileList) => {
      const file = fileList?.[0];
      if (!file) return;
      setSelectedFile(file);
      onFileSelected(file);
    },
    [onFileSelected]
  );

  const onDrop = useCallback(
    (event) => {
      event.preventDefault();
      setIsDragging(false);
      if (disabled) return;
      handleFiles(event.dataTransfer.files);
    },
    [disabled, handleFiles]
  );

  return (
    <div>
      <div
        onDragOver={(e) => {
          e.preventDefault();
          if (!disabled) setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={onDrop}
        onClick={() => !disabled && inputRef.current?.click()}
        className={`flex flex-col items-center justify-center gap-3 rounded-xl border-2 border-dashed px-8 py-16 text-center transition-colors ${
          disabled
            ? "cursor-not-allowed border-border bg-surface opacity-60"
            : isDragging
              ? "cursor-pointer border-coral bg-coral/5"
              : "cursor-pointer border-border bg-surface hover:border-text-dim"
        }`}
      >
        {selectedFile ? (
          <>
            <FileVideo className="h-8 w-8 text-mint" />
            <p className="font-medium">{selectedFile.name}</p>
            <p className="mono-tag text-text-dim">{formatFileSize(selectedFile.size)}</p>
            <p className="text-sm text-text-dim">Click or drop another file to replace it</p>
          </>
        ) : (
          <>
            <UploadCloud className="h-8 w-8 text-text-dim" />
            <p className="font-medium">Drag and drop a video, or click to browse</p>
            <p className="text-sm text-text-dim">
              {ACCEPTED_EXTENSIONS.join(", ")} — up to 500MB
            </p>
          </>
        )}
      </div>

      <input
        ref={inputRef}
        type="file"
        accept={ACCEPTED_EXTENSIONS.join(",")}
        className="hidden"
        disabled={disabled}
        onChange={(e) => handleFiles(e.target.files)}
      />
    </div>
  );
}
