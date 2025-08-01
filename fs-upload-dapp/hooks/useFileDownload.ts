import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Synapse } from "@filoz/synapse-sdk";
import { useEthersSigner } from "@/hooks/useEthers";
import { useAccount } from "wagmi";
import { useNetwork } from "@/hooks/useNetwork";
import { config } from "@/config";

export type DownloadedFile = {
    fileName: string;
    fileSize: number;
    blob: Blob;
    usedCDN: boolean;
};

/**
 * Hook to download a file from the Filecoin network using Synapse SDK.
 */
export const useFileDownload = () => {
    const [progress, setProgress] = useState(0);
    const [status, setStatus] = useState("");
    const [downloadedFile, setDownloadedFile] = useState<DownloadedFile | null>(null);

    const signer = useEthersSigner();
    const { address, chainId } = useAccount();
    const { data: network } = useNetwork();

    const mutation = useMutation({
        mutationKey: ["file-download", address, chainId],
        mutationFn: async (commp: string) => {
            if (!signer) throw new Error("Signer not found");
            if (!address) throw new Error("Address not found");
            if (!chainId) throw new Error("Chain ID not found");
            if (!network) throw new Error("Network not found");

            setProgress(0);
            setDownloadedFile(null);
            setStatus("🔄 Initializing file download from Filecoin...");

            // Create Synapse instance
            setStatus("🔗 Creating Synapse connection...");
            setProgress(10);

            const synapse = await Synapse.create({
                signer,
                disableNonceManager: false,
                withCDN: config.withCDN,
            });

            setStatus("📡 Attempting CDN download...");
            setProgress(30);

            let downloadedData: Uint8Array;
            let usedCDN = false;

            try {
                // Try download with CDN optimization first
                setStatus("🚀 Downloading with CDN optimization...");
                downloadedData = await synapse.download(commp, { withCDN: true });
                usedCDN = true;
                setStatus("✅ Downloaded successfully with CDN!");
                setProgress(80);
            } catch (cdnError) {
                console.warn("CDN download failed, falling back to direct download:", cdnError);
                setStatus("⚠️ CDN failed, trying direct download...");
                setProgress(50);

                try {
                    // Fallback to direct download
                    downloadedData = await synapse.download(commp, { withCDN: false });
                    usedCDN = false;
                    setStatus("✅ Downloaded successfully (direct)!");
                    setProgress(80);
                } catch (directError) {
                    const errorMessage = directError instanceof Error ? directError.message : 'Unknown error';
                    throw new Error(`Download failed: ${errorMessage}`);
                }
            }

            setStatus("🔄 Processing downloaded file...");
            setProgress(90);

            // Convert Uint8Array to Blob
            const blob = new Blob([downloadedData]);

            // Try to determine file type and name
            let fileName = `file-${commp.slice(0, 8)}`;
            let fileType = 'application/octet-stream';

            // Check if it's a text file (JSON, CSV, etc.)
            try {
                const text = new TextDecoder().decode(downloadedData.slice(0, 1024));
                if (text.trim().startsWith('{') || text.trim().startsWith('[')) {
                    fileName += '.json';
                    fileType = 'application/json';
                } else if (text.includes(',') && text.includes('\n')) {
                    fileName += '.csv';
                    fileType = 'text/csv';
                } else if (text.match(/^[\x20-\x7E\s]*$/)) {
                    fileName += '.txt';
                    fileType = 'text/plain';
                }
            } catch (e) {
                // Binary file, keep default
            }

            const finalBlob = new Blob([downloadedData], { type: fileType });

            setProgress(100);
            setDownloadedFile({
                fileName,
                fileSize: downloadedData.length,
                blob: finalBlob,
                usedCDN,
            });

            return {
                fileName,
                fileSize: downloadedData.length,
                usedCDN,
            };
        },
        onSuccess: () => {
            setStatus("🎉 File downloaded successfully!");
            setProgress(100);
        },
        onError: (error) => {
            console.error("Download failed:", error);
            setStatus(`Download failed: ${error.message || "Please try again"}`);
            setProgress(0);
        },
    });

    const handleReset = () => {
        setProgress(0);
        setDownloadedFile(null);
        setStatus("");
    };

    return {
        downloadFileMutation: mutation,
        progress,
        downloadedFile,
        handleReset,
        status,
    };
};
