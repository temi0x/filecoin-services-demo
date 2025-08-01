"use client";
import { useState } from "react";
import { motion } from "framer-motion";
import { useAccount } from "wagmi";
import { useFileDownload } from "@/hooks/useFileDownload";

export const FileDownloader = () => {
  const [commp, setCommp] = useState("");
  const { isConnected } = useAccount();

  const { downloadFileMutation, status, progress, downloadedFile } =
    useFileDownload();
  const { isPending: isLoading, mutateAsync: downloadFile } =
    downloadFileMutation;

  const handleDownload = async () => {
    if (!commp.trim()) return;
    await downloadFile(commp.trim());
  };

  const handleDownloadFile = () => {
    if (!downloadedFile) return;

    const url = URL.createObjectURL(downloadedFile.blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = downloadedFile.fileName || "downloaded-file";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  if (!isConnected) {
    return null;
  }

  return (
    <div className="mt-4 p-6">
      <div className="space-y-4">
        <div className="flex flex-col gap-2">
          <label className="text-sm font-medium text-gray-700">
            File CommP (Content Identifier)
          </label>
          <input
            type="text"
            value={commp}
            onChange={(e) => setCommp(e.target.value)}
            placeholder="Enter CommP hash (e.g., baga6ea4seaqao7s...)"
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            disabled={isLoading}
          />
          <p className="text-xs text-gray-500">
            Enter the CommP hash of the file you want to download from Filecoin
            storage
          </p>
        </div>

        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={handleDownload}
          disabled={!commp.trim() || isLoading || !!downloadedFile}
          className={`w-full px-6 py-3 rounded-[20px] text-center border-2 transition-all
            ${
              !commp.trim() || isLoading || downloadedFile
                ? "border-gray-200 text-gray-400 cursor-not-allowed"
                : "border-secondary text-secondary hover:bg-secondary/70 hover:text-secondary-foreground focus:outline-none focus:ring-2 focus:ring-secondary/50 hover:border-secondary/70 hover:cursor-pointer"
            }
          `}
        >
          {isLoading
            ? "Downloading..."
            : !downloadedFile
            ? "Download File"
            : "Downloaded"}
        </motion.button>

        {isLoading && (
          <div className="w-full bg-gray-200 rounded-full h-2.5">
            <div
              className="bg-blue-500 h-2.5 rounded-full transition-all duration-500"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
        )}

        {status && (
          <div className="text-center">
            <p
              className={`text-sm
                ${
                  status.includes("❌")
                    ? "text-red-500"
                    : status.includes("✅") || status.includes("🎉")
                    ? "text-green-500"
                    : "text-secondary"
                }
              `}
            >
              {status}
            </p>
          </div>
        )}

        {/* Downloaded file info panel */}
        {downloadedFile && !isLoading && (
          <div className="mt-6 bg-background border border-border rounded-xl p-4 text-left">
            <h4 className="font-semibold mb-2 text-foreground">
              File Download Details
            </h4>
            <div className="text-sm text-foreground mb-4">
              <div>
                <span className="font-medium">File name:</span>{" "}
                {downloadedFile.fileName}
              </div>
              <div>
                <span className="font-medium">File size:</span>{" "}
                {downloadedFile.fileSize?.toLocaleString() || "N/A"} bytes
              </div>
              <div className="break-all">
                <span className="font-medium">CommP:</span> {commp}
              </div>
              <div>
                <span className="font-medium">Downloaded with CDN:</span>{" "}
                {downloadedFile.usedCDN ? "✅ Yes" : "❌ No"}
              </div>
            </div>

            <div className="flex gap-3">
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={handleDownloadFile}
                className="flex-1 px-6 py-2 rounded-[20px] text-center border-2 border-green-600 bg-green-600 text-white hover:bg-white hover:text-green-600 transition-all"
              >
                💾 Save to Device
              </motion.button>

              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={() => {
                  setCommp("");
                  // Reset the download state
                  window.location.reload();
                }}
                className="flex-1 px-6 py-2 rounded-[20px] text-center border-2 border-gray-400 text-gray-600 hover:bg-gray-400 hover:text-white transition-all"
              >
                🔄 Download Another
              </motion.button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
