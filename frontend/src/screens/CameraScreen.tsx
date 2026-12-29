import { useEffect, useRef, useState } from "react";
import { Camera, Check, ImagePlus, RotateCcw } from "lucide-react";
import { UI_LABELS, UI_PROMPTS } from "../i18n";
import type { Language, PlantPart } from "../types";

interface CameraScreenProps {
  language: Language;
  onConfirmPhoto: (file: File, plantPart?: PlantPart) => void;
  onPromptChange: (text: string) => void;
}

const DEMO_SAMPLES: Array<{ label: string; url: string; fileName: string; part: PlantPart }> = [
  { label: "American Bollworm", url: "/images/pest_american_bollworm.png", fileName: "american_bollworm.png", part: "boll" },
  { label: "Aphids & Jassids", url: "/images/pest_aphids_jassids.png", fileName: "aphids_jassids.png", part: "leaf" },
  { label: "Bacterial Blight", url: "/images/dis_bacterial_blight.png", fileName: "bacterial_blight_leaf.png", part: "leaf" },
];

export function CameraScreen({ language, onConfirmPhoto, onPromptChange }: CameraScreenProps) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);

  const [cameraReady, setCameraReady] = useState(false);
  const [cameraError, setCameraError] = useState(false);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [pendingFile, setPendingFile] = useState<File | null>(null);
  const [pendingPart, setPendingPart] = useState<PlantPart | undefined>(undefined);

  useEffect(() => {
    let active = true;
    async function openCamera() {
      try {
        if (!navigator.mediaDevices?.getUserMedia) {
          setCameraError(true);
          return;
        }
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: "environment" },
          audio: false,
        });
        if (!active) {
          stream.getTracks().forEach((t) => t.stop());
          return;
        }
        streamRef.current = stream;
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          setCameraReady(true);
        }
      } catch {
        setCameraError(true);
      }
    }
    void openCamera();
    return () => {
      active = false;
      streamRef.current?.getTracks().forEach((t) => t.stop());
    };
  }, []);

  function captureFromVideo() {
    const video = videoRef.current;
    if (!video || !cameraReady) {
      fileInputRef.current?.click();
      return;
    }
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 640;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    canvas.toBlob((blob) => {
      if (!blob) return;
      const file = new File([blob], "cotton_photo.jpg", { type: "image/jpeg" });
      setPendingFile(file);
      setPendingPart(undefined);
      setPreviewUrl(URL.createObjectURL(file));
      onPromptChange(UI_PROMPTS.confirmPhotoPrompt[language]);
    }, "image/jpeg", 0.92);
  }

  function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setPendingFile(file);
    setPendingPart(undefined);
    setPreviewUrl(URL.createObjectURL(file));
    onPromptChange(UI_PROMPTS.confirmPhotoPrompt[language]);
  }

  async function pickDemoSample(sample: (typeof DEMO_SAMPLES)[number]) {
    const res = await fetch(sample.url);
    const blob = await res.blob();
    const file = new File([blob], sample.fileName, { type: blob.type || "image/png" });
    setPendingFile(file);
    setPendingPart(sample.part);
    setPreviewUrl(sample.url);
    onPromptChange(UI_PROMPTS.confirmPhotoPrompt[language]);
  }

  if (previewUrl && pendingFile) {
    return (
      <main className="mx-auto flex max-w-xl flex-col gap-5 px-4 py-5">
        <div className="sunlight-card overflow-hidden rounded-3xl border-4 border-[#111827] bg-white p-2">
          <img
            src={previewUrl}
            alt="Captured cotton plant"
            className="mx-auto aspect-square max-h-80 w-full rounded-2xl object-cover"
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <button
            type="button"
            onClick={() => onConfirmPhoto(pendingFile, pendingPart)}
            className="sunlight-card flex h-28 flex-col items-center justify-center rounded-3xl border-4 border-[#14532D] bg-[#16A34A] text-white"
          >
            <Check className="h-14 w-14" strokeWidth={4} />
            <span className="text-xl font-black">{UI_LABELS.usePhoto[language]}</span>
          </button>

          <button
            type="button"
            onClick={() => {
              setPreviewUrl(null);
              setPendingFile(null);
              onPromptChange(UI_PROMPTS.cameraPrompt[language]);
            }}
            className="sunlight-card flex h-28 flex-col items-center justify-center rounded-3xl border-4 border-[#92400E] bg-[#D97706] text-white"
          >
            <RotateCcw className="h-12 w-12" strokeWidth={3} />
            <span className="text-xl font-black">{UI_LABELS.retake[language]}</span>
          </button>
        </div>
      </main>
    );
  }

  return (
    <main className="mx-auto flex max-w-xl flex-col gap-4 px-4 py-4">
      <div className="relative flex aspect-square max-h-80 w-full items-center justify-center overflow-hidden rounded-3xl border-4 border-[#D97706] bg-gray-900 shadow-lg">
        {!cameraError ? (
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className="h-full w-full object-cover"
          />
        ) : (
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="flex flex-col items-center gap-3 p-6 text-white"
          >
            <ImagePlus className="h-20 w-20 text-amber-400" strokeWidth={2.2} />
            <span className="text-2xl font-black">{UI_LABELS.pickFile[language]}</span>
          </button>
        )}
        <div className="pointer-events-none absolute inset-6 rounded-2xl border-4 border-dashed border-amber-300/80" />
      </div>

      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        capture="environment"
        onChange={handleFileChange}
        className="hidden"
      />

      <div className="flex items-center justify-center gap-4">
        <button
          type="button"
          onClick={captureFromVideo}
          aria-label="Take Photo"
          className="sunlight-card flex h-24 w-24 items-center justify-center rounded-full border-8 border-[#92400E] bg-[#D97706] text-white"
        >
          <Camera className="h-12 w-12" strokeWidth={2.8} />
        </button>

        <button
          type="button"
          onClick={() => fileInputRef.current?.click()}
          className="sunlight-card flex h-20 items-center gap-2 rounded-2xl border-4 border-[#111827] bg-white px-5 text-xl font-black text-[#111827]"
        >
          <ImagePlus className="h-8 w-8" strokeWidth={2.6} />
          <span>{UI_LABELS.pickFile[language]}</span>
        </button>
      </div>

      {/* Built-in demo samples so judges can test immediately without a camera */}
      <div className="mt-2 rounded-2xl border-2 border-[#14532D]/20 bg-white/80 p-3">
        <div className="grid grid-cols-3 gap-2">
          {DEMO_SAMPLES.map((sample) => (
            <button
              key={sample.fileName}
              type="button"
              onClick={() => void pickDemoSample(sample)}
              className="flex flex-col items-center overflow-hidden rounded-xl border-2 border-gray-300 bg-white p-1.5 transition hover:border-[#D97706]"
            >
              <img
                src={sample.url}
                alt={sample.label}
                className="aspect-square w-full rounded-lg object-cover"
              />
              <span className="mt-1 truncate text-xs font-extrabold text-[#111827]">
                {sample.label}
              </span>
            </button>
          ))}
        </div>
      </div>
    </main>
  );
}
