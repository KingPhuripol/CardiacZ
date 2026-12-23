// @ts-nocheck
/* eslint-disable */
import React, { useState, useRef } from "react";
import axios, { AxiosResponse, AxiosError } from "axios";
import { useTranslation } from "react-i18next";
import {
  Upload,
  Loader,
  Mic,
  Square,
  Trash2,
  Download,
  BarChart2,
  TrendingUp,
  Shield,
  List,
  Activity,
  AlertTriangle,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Cell,
  AreaChart,
  Area,
} from "recharts";

// --- Types ---
interface AnalysisResult {
  analysis_method: "rules" | "language_model" | null;
  predicted_condition: string;
  confidence: number;
  medical_info: {
    description: string;
    recommendations?: string[];
    severity?: string;
    urgency?: string;
  };
  probabilities: Record<string, number>;
  waveform?: number[];
}

interface PreCheckData {
  age: string;
  gender: string;
  additionalInfo: string;
}

// --- Utility ---
const getConditionColor = (condition: string): string => {
  const colors: Record<string, string> = {
    normal: "#10B981", // emerald-500
    murmur: "#F59E0B", // amber-500
    extrastole: "#EF4444", // red-500
    extrahls: "#8B5CF6", // violet-500
    artifact: "#6B7280", // gray-500
  };
  return colors[condition] || "#6366F1";
};

async function callBackendWithRetry<T>(
  url: string,
  options: any,
  maxRetries: number = 3
): Promise<AxiosResponse<T>> {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await axios(url, options);
    } catch (error) {
      if (i === maxRetries - 1) throw error;
      await new Promise((resolve) => setTimeout(resolve, 1000 * (i + 1)));
    }
  }
  throw new Error("Max retries exceeded");
}

// --- Main Component ---
const AnalysisView: React.FC<{ preCheckData: PreCheckData | null }> = ({
  preCheckData,
}) => {
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(
    null
  );

  if (analysisResult) {
    return (
      <ResultDisplay
        result={analysisResult}
        onBack={() => setAnalysisResult(null)}
      />
    );
  }

  return (
    <AnalysisInput
      onAnalysisComplete={setAnalysisResult}
      preCheckData={preCheckData}
    />
  );
};

// --- Input Component ---
const AnalysisInput: React.FC<{
  onAnalysisComplete: (r: AnalysisResult) => void;
  preCheckData: PreCheckData | null;
}> = ({ onAnalysisComplete, preCheckData }) => {
  const { t } = useTranslation();
  const [file, setFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [audioURL, setAudioURL] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const [isFromRecording, setIsFromRecording] = useState(false); // Track if audio is from recording
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunks = useRef<Blob[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (selectedFile: File | null) => {
    if (selectedFile) {
      setFile(selectedFile);
      setAudioURL(URL.createObjectURL(selectedFile));
      setError("");
      setIsFromRecording(false);
    }
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      setIsRecording(true);
      setAudioURL("");
      setFile(null);
      setIsFromRecording(true);
      audioChunks.current = [];
      const recorder = new MediaRecorder(stream);
      mediaRecorderRef.current = recorder;
      recorder.ondataavailable = (e) => audioChunks.current.push(e.data);
      recorder.onstop = () => {
        const audioBlob = new Blob(audioChunks.current, { type: "audio/wav" });
        setAudioURL(URL.createObjectURL(audioBlob));
        setFile(
          new File([audioBlob], `recording-${Date.now()}.wav`, {
            type: "audio/wav",
          })
        );
      };
      recorder.start();
    } catch (err) {
      setError("Microphone access denied or not available.");
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      mediaRecorderRef.current.stream.getTracks().forEach((t) => t.stop());
    }
  };

  const handleDiagnose = async () => {
    if (!file) return;
    setIsLoading(true);
    setError("");
    const formData = new FormData();
    formData.append("file", file);
    if (preCheckData?.age) formData.append("patient_age", preCheckData.age);
    if (preCheckData?.gender)
      formData.append("patient_gender", preCheckData.gender);
    if (preCheckData?.additionalInfo)
      formData.append("symptoms", preCheckData.additionalInfo);
    // Recordings get a waveform and no result
    formData.append("waveform_only", isFromRecording ? "true" : "false");

    try {
      const response = await callBackendWithRetry<AnalysisResult>(
        "/api/analyze/enhanced",
        {
          method: "POST",
          data: formData,
          headers: { "Content-Type": "multipart/form-data" },
        }
      );
      onAnalysisComplete(response.data);
    } catch (err: any) {
      setError(
        err.response?.data?.detail || "Analysis failed. Please try again."
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-8">
      <div className="bg-white dark:bg-slate-800 rounded-3xl shadow-sm p-8">
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6 text-center">
          Heart Sound Analysis
        </h2>

        <div className="grid md:grid-cols-2 gap-6 mb-8">
          {/* Recording Option */}
          <div className="p-6 bg-slate-50 dark:bg-slate-700/30 rounded-2xl hover:bg-blue-50 dark:hover:bg-blue-900/20 transition-all duration-300 cursor-pointer group flex flex-col items-center justify-center text-center">
            <button
              onClick={isRecording ? stopRecording : startRecording}
              className={`w-16 h-16 rounded-full flex items-center justify-center mb-4 transition-all shadow-lg ${
                isRecording
                  ? "bg-red-500 animate-pulse shadow-red-500/30"
                  : "bg-blue-600 group-hover:bg-blue-700 shadow-blue-600/30"
              }`}
            >
              {isRecording ? (
                <Square className="text-white w-6 h-6" />
              ) : (
                <Mic className="text-white w-6 h-6" />
              )}
            </button>
            <h3 className="font-bold text-slate-900 dark:text-white mb-1">
              Record Audio
            </h3>
            <p className="text-sm text-slate-500 dark:text-slate-400">
              See the waveform only. Recordings are not analysed
            </p>
          </div>

          {/* Upload Option */}
          <div
            className="p-6 bg-slate-50 dark:bg-slate-700/30 rounded-2xl hover:bg-blue-50 dark:hover:bg-blue-900/20 transition-all duration-300 cursor-pointer group flex flex-col items-center justify-center text-center"
            onClick={() => fileInputRef.current?.click()}
          >
            <input
              type="file"
              ref={fileInputRef}
              onChange={(e) => handleFileChange(e.target.files?.[0] || null)}
              className="hidden"
              accept="audio/*"
            />
            <div className="w-16 h-16 bg-white dark:bg-slate-600 rounded-full flex items-center justify-center mb-4 shadow-md group-hover:scale-110 transition-transform">
              <Upload className="text-blue-600 dark:text-blue-400 w-8 h-8" />
            </div>
            <h3 className="font-bold text-slate-900 dark:text-white mb-1">
              Upload File
            </h3>
            <p className="text-sm text-slate-500 dark:text-slate-400">
              Select a WAV or MP3 file from your device
            </p>
          </div>
        </div>

        {/* Audio Preview */}
        {audioURL && (
          <div className="mb-8 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-xl border border-blue-100 dark:border-blue-800/50">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm font-bold text-blue-800 dark:text-blue-300">
                Selected Audio
              </span>
              <button
                onClick={() => {
                  setFile(null);
                  setAudioURL("");
                }}
                className="text-red-500 hover:text-red-600 p-1 hover:bg-red-50 rounded-lg transition-colors"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
            <audio controls src={audioURL} className="w-full h-10 rounded-lg" />
          </div>
        )}

        {/* Action Button */}
        <button
          onClick={handleDiagnose}
          disabled={!file || isLoading}
          className="w-full py-4 bg-blue-600 text-white font-bold rounded-xl hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 transition-all shadow-lg shadow-blue-600/20 hover:shadow-blue-600/40 transform hover:-translate-y-0.5"
        >
          {isLoading ? (
            <Loader className="animate-spin w-5 h-5" />
          ) : (
            <Activity className="w-5 h-5" />
          )}
          {isLoading ? "Analyzing Heart Sounds..." : "Run Analysis"}
        </button>

        {error && (
          <div className="mt-6 p-4 bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 rounded-xl text-sm text-center font-medium">
            {error}
          </div>
        )}
      </div>
    </div>
  );
};

// --- Result Display ---
const ResultDisplay: React.FC<{
  result: AnalysisResult;
  onBack: () => void;
}> = ({ result, onBack }) => {
  const { t } = useTranslation();
  const [view, setView] = useState<"chart" | "report">("chart");

  const analysed = Boolean(result.analysis_method);

  const data = Object.entries(result.probabilities ?? {})
    .map(([condition, prob]) => ({
      name: condition.charAt(0).toUpperCase() + condition.slice(1),
      prob: Math.round(prob * 100),
      color: getConditionColor(condition),
    }))
    .sort((a, b) => b.prob - a.prob);

  const waveformData =
    result.waveform?.map((amp, index) => ({
      index,
      amplitude: amp,
    })) || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white dark:bg-slate-800 rounded-2xl shadow-lg p-8 border border-slate-200 dark:border-slate-700 text-center">
        <div className="inline-flex p-3 bg-blue-50 dark:bg-blue-900/30 rounded-full mb-4">
          <Activity className="w-8 h-8 text-blue-600 dark:text-blue-400" />
        </div>
        <h2 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">
          {analysed ? "Experimental Result" : "Recording Not Analysed"}
        </h2>
        {analysed && (
          <p className="text-slate-500 dark:text-slate-400">
            Highest-scoring label:{" "}
            <span className="font-bold text-blue-600 dark:text-blue-400">
              {result.predicted_condition.replace(/_/g, " ").toUpperCase()}
            </span>
          </p>
        )}
        <div
          role="note"
          className="mt-6 p-4 flex items-start gap-3 text-left text-sm bg-amber-50 dark:bg-amber-900/20 text-amber-900 dark:text-amber-200 border border-amber-200 dark:border-amber-800 rounded-xl"
        >
          <AlertTriangle className="w-5 h-5 flex-shrink-0" />
          <span>
            {!analysed
              ? "This demo only draws the waveform of a microphone recording. It does not check your heart."
              : result.analysis_method === "rules"
              ? "This label comes from hand-written signal rules, not a trained model, and it is often wrong."
              : "This label is a language model's guess from a few signal measurements. It has not been tested."}{" "}
            It is not a diagnosis, and it cannot tell you that your heart is
            healthy. If you have symptoms, see a doctor.
          </span>
        </div>
      </div>

      {/* Waveform Visualization */}
      {waveformData.length > 0 && (
        <div className="bg-white dark:bg-slate-800 rounded-2xl shadow-lg border border-slate-200 dark:border-slate-700 p-6">
          <h3 className="font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
            <Activity className="w-5 h-5 text-blue-500" />
            Heart Sound Waveform
          </h3>
          <div className="h-48 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={waveformData}>
                <defs>
                  <linearGradient id="colorAmp" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.8} />
                    <stop offset="95%" stopColor="#3B82F6" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="#E2E8F0"
                  opacity={0.5}
                />
                <XAxis dataKey="index" hide />
                <YAxis hide domain={["auto", "auto"]} />
                <Tooltip
                  contentStyle={{
                    borderRadius: "8px",
                    border: "none",
                    boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)",
                  }}
                  formatter={(value: any) => [value.toFixed(4), "Amplitude"]}
                  labelFormatter={() => ""}
                />
                <Area
                  type="monotone"
                  dataKey="amplitude"
                  stroke="#3B82F6"
                  fillOpacity={1}
                  fill="url(#colorAmp)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
          <p className="text-xs text-center text-slate-400 mt-2">
            Visual representation of the heart sound signal amplitude over time
          </p>
        </div>
      )}

      {analysed && (<>
      {/* View Toggle */}
      <div className="flex justify-center gap-4">
        <button
          onClick={() => setView("chart")}
          className={`px-6 py-2 rounded-lg font-medium transition-all ${
            view === "chart"
              ? "bg-blue-600 text-white shadow-md"
              : "bg-white text-slate-600 hover:bg-slate-50"
          }`}
        >
          Label Scores
        </button>
        <button
          onClick={() => setView("report")}
          className={`px-6 py-2 rounded-lg font-medium transition-all ${
            view === "report"
              ? "bg-blue-600 text-white shadow-md"
              : "bg-white text-slate-600 hover:bg-slate-50"
          }`}
        >
          Detailed Report
        </button>
      </div>

      {/* Content */}
      <div className="bg-white dark:bg-slate-800 rounded-2xl shadow-lg border border-slate-200 dark:border-slate-700 p-6">
        {view === "chart" ? (
          <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={data}
                margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
              >
                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="#E2E8F0"
                />
                <XAxis dataKey="name" axisLine={false} tickLine={false} />
                <YAxis
                  axisLine={false}
                  tickLine={false}
                  tickFormatter={(v) => `${v}%`}
                />
                <Tooltip
                  cursor={{ fill: "transparent" }}
                  contentStyle={{
                    borderRadius: "8px",
                    border: "none",
                    boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)",
                  }}
                />
                <Bar dataKey="prob" radius={[4, 4, 0, 0]}>
                  {data.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <div className="space-y-6">
            <div className="p-4 bg-slate-50 dark:bg-slate-700/30 rounded-xl">
              <h3 className="font-bold text-slate-900 dark:text-white mb-2">
                What this label means
              </h3>
              <p className="text-slate-600 dark:text-slate-300 leading-relaxed">
                {result.medical_info.description}
              </p>
            </div>

            <div>
              <div className="p-4 border border-slate-200 dark:border-slate-600 rounded-xl">
                <div className="flex items-center gap-2 mb-2">
                  <Shield className="w-5 h-5 text-blue-600" />
                  <h4 className="font-semibold text-slate-900 dark:text-white">
                    Score (not a probability of disease)
                  </h4>
                </div>
                <div className="text-2xl font-bold text-blue-600 dark:text-blue-400">
                  {result.confidence}%
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      </>)}

      <div className="text-center pt-4">
        <button
          onClick={onBack}
          className="px-8 py-3 bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium rounded-xl transition-colors"
        >
          Start New Analysis
        </button>
      </div>
    </div>
  );
};

export default AnalysisView;
