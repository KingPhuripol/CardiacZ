import React, { useState, useRef, useEffect } from "react";
import { Mic, Heart, BarChart2, Trash2, Square, Sparkles } from "lucide-react";
import { useTranslation } from "../i18n";
import DrMayaAvatar from "./DrMayaAvatar";

// Simple Markdown renderer for chat responses
const renderMarkdown = (text: string) => {
  if (!text) return null;

  // Split by lines and process
  const lines = text.split("\n");
  const elements: React.ReactNode[] = [];
  let listItems: string[] = [];
  let listType: "ul" | "ol" | null = null;

  const flushList = () => {
    if (listItems.length > 0) {
      const ListTag = listType === "ol" ? "ol" : "ul";
      elements.push(
        <ListTag
          key={elements.length}
          className={
            listType === "ol"
              ? "list-decimal list-inside space-y-1 my-2"
              : "list-disc list-inside space-y-1 my-2"
          }
        >
          {listItems.map((item, i) => (
            <li
              key={i}
              dangerouslySetInnerHTML={{ __html: formatInline(item) }}
            />
          ))}
        </ListTag>
      );
      listItems = [];
      listType = null;
    }
  };

  const formatInline = (line: string): string => {
    // Bold: **text** or __text__
    line = line.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    line = line.replace(/__(.+?)__/g, "<strong>$1</strong>");
    // Italic: *text* or _text_
    line = line.replace(/\*(.+?)\*/g, "<em>$1</em>");
    line = line.replace(/_(.+?)_/g, "<em>$1</em>");
    return line;
  };

  lines.forEach((line, idx) => {
    const trimmed = line.trim();

    // Numbered list: 1. item
    const olMatch = trimmed.match(/^(\d+)\.\s+(.+)$/);
    if (olMatch) {
      if (listType !== "ol") flushList();
      listType = "ol";
      listItems.push(olMatch[2]);
      return;
    }

    // Bullet list: - item or * item
    const ulMatch = trimmed.match(/^[-*]\s+(.+)$/);
    if (ulMatch) {
      if (listType !== "ul") flushList();
      listType = "ul";
      listItems.push(ulMatch[1]);
      return;
    }

    // Not a list item - flush any pending list
    flushList();

    // Empty line
    if (!trimmed) {
      elements.push(<br key={elements.length} />);
      return;
    }

    // Regular paragraph
    elements.push(
      <p
        key={elements.length}
        className="my-1"
        dangerouslySetInnerHTML={{ __html: formatInline(trimmed) }}
      />
    );
  });

  flushList();
  return <>{elements}</>;
};

interface VoiceTalkResponse {
  transcribed_text: string;
  response_text: string;
  audio_url: string;
  language: string;
  timestamp: string;
}

interface VoiceTalkProps {
  context?: {
    diagnosis?: string;
    confidence?: number;
    patient?: {
      name?: string | null;
      age?: string | undefined;
      gender?: string | undefined;
      bloodType?: string | undefined;
      weightKg?: string | undefined;
      heightCm?: string | undefined;
      medicalHistory?: string[] | undefined;
      medications?: string | undefined;
      notes?: string | undefined;
    };
  };
  theme?: string;
}

const CardiacZTalk = ({ context }: VoiceTalkProps) => {
  const { i18n } = useTranslation();
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  // Initialize UI language: localStorage -> i18n.language -> default "en"
  let initialLanguage = "en" as string;
  try {
    const saved = localStorage.getItem("cz_lang");
    if (saved === "th" || saved === "en") initialLanguage = saved;
    else {
      const init = (i18n as any)?.language;
      initialLanguage = init === "th" ? "th" : "en";
    }
  } catch (_) {
    // ignore storage errors
  }
  const [language, setLanguage] = useState(initialLanguage);
  const [conversation, setConversation] = useState([] as any[]);
  const [currentAudio, setCurrentAudio] = useState(null as any);
  const [isPlaying, setIsPlaying] = useState(false);
  const [playingUrl, setPlayingUrl] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [systemStatus, setSystemStatus] = useState(null as any);
  const [recordingTime, setRecordingTime] = useState(0);
  const [micPermission, setMicPermission] = useState("unknown");
  const [textInput, setTextInput] = useState("");
  const [inputMode, setInputMode] = useState<"voice" | "text">("voice");

  const mediaRecorderRef = useRef(null as any);
  const audioChunksRef = useRef([] as any[]);
  const streamRef = useRef(null as any);
  const recordingIntervalRef = useRef(null as any);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Check system status on component mount
  useEffect(() => {
    checkSystemStatus();
  }, []);

  // Scroll to bottom on new message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [conversation, isProcessing]);

  // Persist language preference
  useEffect(() => {
    try {
      localStorage.setItem("cz_lang", language);
    } catch (_) {
      // ignore
    }
  }, [language]);

  useEffect(() => {
    if (isRecording) {
      recordingIntervalRef.current = setInterval(() => {
        setRecordingTime((prev) => prev + 1);
      }, 1000);
    } else {
      setRecordingTime(0);
      if (recordingIntervalRef.current) {
        clearInterval(recordingIntervalRef.current);
      }
    }

    return () => {
      if (recordingIntervalRef.current) {
        clearInterval(recordingIntervalRef.current);
      }
    };
  }, [isRecording]);

  const checkSystemStatus = async () => {
    try {
      const response = await fetch("/api/talk/status");
      if (response.ok) {
        const status = await response.json();
        setSystemStatus(status);
      }
    } catch (err) {
      console.error("Failed to check system status:", err);
    }
  };

  const startRecording = async () => {
    try {
      setError("");

      // Check if browser supports getUserMedia
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error("Your browser doesn't support audio recording");
      }

      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          sampleRate: 44100,
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        },
      });

      streamRef.current = stream;

      // Check if MediaRecorder is supported
      if (!window.MediaRecorder) {
        throw new Error("MediaRecorder is not supported in your browser");
      }

      let options: MediaRecorderOptions = {};

      // Try different MIME types for better browser compatibility
      if (MediaRecorder.isTypeSupported("audio/webm;codecs=opus")) {
        options.mimeType = "audio/webm;codecs=opus";
      } else if (MediaRecorder.isTypeSupported("audio/webm")) {
        options.mimeType = "audio/webm";
      } else if (MediaRecorder.isTypeSupported("audio/mp4")) {
        options.mimeType = "audio/mp4";
      } else if (MediaRecorder.isTypeSupported("audio/wav")) {
        options.mimeType = "audio/wav";
      }

      const mediaRecorder = new MediaRecorder(stream, options);
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
          console.log(`Audio chunk received: ${event.data.size} bytes`);
        }
      };

      mediaRecorder.onstop = () => {
        console.log("MediaRecorder stopped, processing recording...");
        processRecording();
      };

      mediaRecorder.onerror = (event) => {
        console.error("MediaRecorder error:", event);
        setError(
          language === "th"
            ? "Recording error occurred"
            : "Error occurred while recording"
        );
      };

      mediaRecorder.start(1000);
      setIsRecording(true);
      setMicPermission("granted");
      console.log(
        "Recording started with MIME type:",
        options.mimeType || "default"
      );
    } catch (err: any) {
      console.error("Error starting recording:", err);

      let errorMessage = "";
      if (err.name === "NotAllowedError") {
        setMicPermission("denied");
        errorMessage =
          language === "th"
            ? "Microphone access denied. Please allow microphone access in your browser"
            : "Microphone access denied. Please allow microphone access in your browser.";
      } else if (err.name === "NotFoundError") {
        setMicPermission("denied");
        errorMessage =
          language === "th"
            ? "No microphone found. Please check that your device has a working microphone"
            : "No microphone found. Please check if your device has a working microphone.";
      } else if (err.name === "NotSupportedError") {
        setMicPermission("denied");
        errorMessage =
          language === "th"
            ? "Browser doesn't support audio recording. Please use Chrome or Firefox"
            : "Audio recording not supported in this browser. Please use Chrome or Firefox.";
      } else {
        errorMessage =
          language === "th"
            ? `Error occurred: ${err.message}`
            : `Error: ${err.message}`;
      }

      setError(errorMessage);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);

      if (streamRef.current) {
        streamRef.current.getTracks().forEach((track) => track.stop());
      }
    }
  };

  const processRecording = async () => {
    if (audioChunksRef.current.length === 0) {
      setError(
        language === "th"
          ? "No audio data found. Please try again"
          : "No audio data found. Please try again."
      );
      return;
    }

    setIsProcessing(true);
    console.log(
      "Processing recording with",
      audioChunksRef.current.length,
      "chunks"
    );

    try {
      // Create audio blob with detected MIME type
      let mimeType = "audio/webm;codecs=opus";
      if (mediaRecorderRef.current) {
        mimeType = mediaRecorderRef.current.mimeType || mimeType;
      }

      const audioBlob = new Blob(audioChunksRef.current, { type: mimeType });
      console.log(
        "Audio blob created:",
        audioBlob.size,
        "bytes, type:",
        mimeType
      );

      // Validate audio blob size
      if (audioBlob.size < 1000) {
        throw new Error("Audio recording too short or empty");
      }

      const formData = new FormData();

      // Use appropriate file extension based on MIME type
      let filename = `recording-${Date.now()}`;
      if (mimeType.includes("webm")) {
        filename += ".webm";
      } else if (mimeType.includes("mp4")) {
        filename += ".mp4";
      } else if (mimeType.includes("wav")) {
        filename += ".wav";
      } else {
        filename += ".webm"; // default
      }

      formData.append("file", audioBlob, filename);
      formData.append("language", language);

      if (context) {
        formData.append("context", JSON.stringify(context));
      }

      console.log(
        "Sending request to /api/talk with file:",
        filename,
        "language:",
        language
      );

      const response = await fetch("/api/talk", {
        method: "POST",
        body: formData,
      });

      console.log("Response status:", response.status, response.statusText);

      if (!response.ok) {
        const errorText = await response.text();
        console.error("Server error response:", errorText);
        throw new Error(
          `HTTP ${response.status}: ${response.statusText} - ${errorText}`
        );
      }

      const result: VoiceTalkResponse = await response.json();
      console.log("Voice talk result:", result);

      setConversation((prev: VoiceTalkResponse[]) => [...prev, result]);

      // Auto-play the response
      if (result.audio_url) {
        playAudio(result.audio_url);
      }
    } catch (err: any) {
      console.error("Error processing recording:", err);

      let errorMessage = "";
      if (err.message.includes("HTTP 413")) {
        errorMessage =
          language === "th"
            ? "Audio file is too large. Please record a shorter audio"
            : "Audio file too large. Please record shorter audio.";
      } else if (err.message.includes("HTTP 422")) {
        errorMessage =
          language === "th"
            ? "Invalid audio file format. Please try again"
            : "Invalid audio format. Please try again.";
      } else if (err.message.includes("short or empty")) {
        errorMessage =
          language === "th"
            ? "Recording is too short. Please speak longer"
            : "Recording too short. Please speak longer.";
      } else {
        errorMessage =
          language === "th"
            ? `Error in audio processing: ${err.message}`
            : `Error processing audio: ${err.message}`;
      }

      setError(errorMessage);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleTextSubmit = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!textInput.trim() || isProcessing) return;

    const textToSend = textInput;
    setTextInput(""); // Clear input immediately
    setIsProcessing(true);

    try {
      const response = await fetch("/api/talk/text", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          text: textToSend,
          language: language,
          context: context,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result: VoiceTalkResponse = await response.json();
      setConversation((prev) => [...prev, result]);

      if (result.audio_url) {
        playAudio(result.audio_url);
      }
    } catch (err: any) {
      console.error("Error sending text:", err);
      setError(
        language === "th"
          ? "เกิดข้อผิดพลาดในการส่งข้อความ"
          : "Error sending message"
      );
    } finally {
      setIsProcessing(false);
    }
  };

  const playAudio = (audioUrl: string) => {
    if (currentAudio) {
      currentAudio.pause();
    }
    setPlayingUrl(audioUrl);

    console.log("Attempting to play audio:", audioUrl);
    const audio = new Audio(`/api${audioUrl}`);

    audio.onloadstart = () => {
      console.log("Audio loading started");
      setIsPlaying(true);
    };

    audio.oncanplay = () => {
      console.log("Audio can play");
    };

    audio.onended = () => {
      console.log("Audio playback ended");
      setIsPlaying(false);
      setPlayingUrl(null);
    };

    audio.onerror = (event) => {
      console.error("Audio playback error:", event);
      setIsPlaying(false);
      setPlayingUrl(null);
      setError(
        language === "th"
          ? "Cannot play response audio. Please check your connection"
          : "Cannot play response audio. Please check your connection."
      );
    };

    setCurrentAudio(audio);
    audio.play().catch((err) => {
      console.error("Error playing audio:", err);
      setIsPlaying(false);
      setPlayingUrl(null);
      setError(
        language === "th"
          ? "Cannot play audio. Please check your browser audio settings"
          : "Cannot play audio. Please check your browser's audio settings."
      );
    });
  };

  const stopAudio = () => {
    if (currentAudio) {
      currentAudio.pause();
      setIsPlaying(false);
      setPlayingUrl(null);
    }
  };

  const clearConversation = () => {
    setConversation([]);
    setError("");
    if (currentAudio) {
      currentAudio.pause();
      setIsPlaying(false);
      setPlayingUrl(null);
    }
  };

  const testMicrophone = async () => {
    try {
      setError("");
      console.log("Testing microphone access...");

      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      console.log("Microphone access granted");

      // Stop the test stream
      stream.getTracks().forEach((track) => track.stop());

      setMicPermission("granted");
      setError(
        language === "th" ? "Microphone ready!" : "Microphone is ready!"
      );

      // Clear success message after 3 seconds
      setTimeout(() => setError(""), 3000);
    } catch (err: any) {
      console.error("Microphone test failed:", err);
      setMicPermission("denied");

      let errorMessage = "";
      if (err.name === "NotAllowedError") {
        errorMessage =
          language === "th"
            ? "Please allow microphone access in your browser and try again"
            : "Please allow microphone access in your browser and try again";
      } else if (err.name === "NotFoundError") {
        errorMessage =
          language === "th"
            ? "Microphone not found. Please check your device"
            : "No microphone found. Please check your device";
      } else {
        errorMessage =
          language === "th"
            ? `Microphone problem: ${err.message}`
            : `Microphone issue: ${err.message}`;
      }

      setError(errorMessage);
    }
  };

  const toggleLanguage = () => {
    const next = language === "th" ? "en" : "th";
    setLanguage(next);
    // Best-effort sync with i18n if available
    try {
      const changer = (i18n as any)?.changeLanguage;
      if (typeof changer === "function") changer(next);
    } catch (_) {
      // ignore
    }
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, "0")}`;
  };

  const [showInfo, setShowInfo] = useState(false);

  return (
    <div className="max-w-4xl mx-auto h-full flex flex-col bg-white dark:bg-slate-800 rounded-3xl shadow-sm overflow-hidden">
      {/* Header */}
      <div className="px-6 py-4 border-b border-slate-100 dark:border-slate-700 flex items-center justify-between bg-white dark:bg-slate-800 z-10">
        <div className="flex items-center gap-3">
          <DrMayaAvatar size="md" />
          <div>
            <h1 className="text-lg font-bold text-slate-900 dark:text-white">
              Dr. Maya (AI)
            </h1>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              {language === "th"
                ? "ผู้ช่วยแพทย์อัจฉริยะ"
                : "AI Medical Assistant"}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowInfo(!showInfo)}
            className={`p-2 rounded-full transition-colors ${
              showInfo
                ? "bg-blue-50 text-blue-600 dark:bg-blue-900/20 dark:text-blue-400"
                : "text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-700"
            }`}
          >
            <BarChart2 className="w-5 h-5" />
          </button>
          <button
            onClick={toggleLanguage}
            className="px-3 py-1.5 text-xs font-bold text-slate-600 dark:text-slate-300 bg-slate-100 dark:bg-slate-700 rounded-full hover:bg-slate-200 dark:hover:bg-slate-600 transition-colors"
          >
            {language === "th" ? "TH" : "EN"}
          </button>
          {conversation.length > 0 && (
            <button
              onClick={clearConversation}
              className="p-2 text-slate-400 hover:text-red-500 transition-colors"
              title={language === "th" ? "ล้างการสนทนา" : "Clear Chat"}
            >
              <Trash2 className="w-5 h-5" />
            </button>
          )}
        </div>
      </div>

      {/* Info Panel (Collapsible) */}
      {showInfo && (
        <div className="bg-slate-50 dark:bg-slate-900/50 border-b border-slate-100 dark:border-slate-700 p-4 grid grid-cols-1 md:grid-cols-2 gap-4 animate-in slide-in-from-top-2">
          <div className="flex items-center justify-between p-3 bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700">
            <span className="text-sm font-medium text-slate-500 dark:text-slate-400">
              System Status
            </span>
            <div className="flex items-center gap-2">
              <div
                className={`w-2 h-2 rounded-full ${
                  systemStatus ? "bg-emerald-500" : "bg-slate-300"
                }`}
              />
              <span className="text-xs font-medium text-slate-700 dark:text-slate-300">
                {micPermission === "granted" ? "Ready" : "Check Mic"}
              </span>
            </div>
          </div>
          {context?.diagnosis && (
            <div className="flex items-center justify-between p-3 bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700">
              <span className="text-sm font-medium text-slate-500 dark:text-slate-400">
                Diagnosis
              </span>
              <div className="text-right">
                <p className="text-sm font-bold text-slate-900 dark:text-white">
                  {context.diagnosis}
                </p>
                <p className="text-xs text-slate-500">
                  {context.confidence}% confidence
                </p>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Chat Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-6 bg-slate-50/30 dark:bg-slate-900/10 scroll-smooth">
        {conversation.length === 0 && !isProcessing ? (
          <div className="h-full flex flex-col items-center justify-center text-center space-y-6 opacity-0 animate-in fade-in duration-700">
            <div className="relative">
              <DrMayaAvatar size="xl" className="shadow-xl" />
              <div className="absolute -bottom-2 -right-2 bg-white dark:bg-slate-800 rounded-full p-2 shadow-md">
                <Sparkles className="w-5 h-5 text-yellow-400" />
              </div>
            </div>
            <div className="max-w-xs mx-auto">
              <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">
                {language === "th"
                  ? "สวัสดีค่ะ หมอมายาค่ะ"
                  : "Hello, I'm Dr. Maya"}
              </h3>
              <p className="text-sm text-slate-500 dark:text-slate-400 leading-relaxed">
                {language === "th"
                  ? "หมอเป็น AI ที่จะมาช่วยดูแลสุขภาพหัวใจของคุณ มีอะไรให้หมอช่วยไหมคะ?"
                  : "I'm your AI medical assistant. How can I help you with your heart health today?"}
              </p>
            </div>

            {/* Example Questions */}
            <div className="w-full max-w-md space-y-2 px-4">
              <p className="text-xs font-medium text-slate-400 dark:text-slate-500 uppercase tracking-wide">
                {language === "th"
                  ? "ลองถามคำถามเหล่านี้"
                  : "Try asking these questions"}
              </p>
              <div className="grid gap-2">
                {(language === "th"
                  ? [
                      "อาการเจ็บหน้าอกแบบไหนที่ควรไปพบแพทย์?",
                      "หัวใจเต้นเร็วผิดปกติอันตรายไหม?",
                      "วิธีดูแลสุขภาพหัวใจที่ดีมีอะไรบ้าง?",
                      "ผลการวิเคราะห์เสียงหัวใจหมายความว่าอะไร?",
                    ]
                  : [
                      "What chest pain symptoms should I see a doctor for?",
                      "Is irregular heartbeat dangerous?",
                      "What are good heart health practices?",
                      "What does my heart sound analysis mean?",
                    ]
                ).map((question, idx) => (
                  <button
                    key={idx}
                    onClick={() => {
                      setTextInput(question);
                      setInputMode("text");
                    }}
                    className="w-full text-left px-4 py-3 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl text-sm text-slate-700 dark:text-slate-300 hover:border-blue-300 dark:hover:border-blue-600 hover:shadow-sm transition-all group"
                  >
                    <span className="flex items-center gap-2">
                      <span className="w-6 h-6 rounded-full bg-blue-50 dark:bg-blue-900/20 flex items-center justify-center text-blue-500 text-xs font-bold group-hover:bg-blue-100 dark:group-hover:bg-blue-900/40 transition-colors">
                        {idx + 1}
                      </span>
                      {question}
                    </span>
                  </button>
                ))}
              </div>
            </div>

            <div className="flex gap-2 pt-2">
              <button
                onClick={() => setInputMode("text")}
                className="px-4 py-2 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-full text-xs font-medium text-slate-600 dark:text-slate-300 hover:shadow-md transition-all flex items-center gap-2"
              >
                {language === "th" ? "พิมพ์คุยกัน" : "Type to chat"}
              </button>
              <button
                onClick={testMicrophone}
                className="px-4 py-2 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-full text-xs font-medium text-slate-600 dark:text-slate-300 hover:shadow-md transition-all flex items-center gap-2"
              >
                <Mic className="w-3 h-3" />
                {language === "th" ? "ทดสอบเสียง" : "Test voice"}
              </button>
            </div>
          </div>
        ) : (
          <>
            {conversation.map((item, index) => (
              <div
                key={index}
                className="space-y-4 animate-in slide-in-from-bottom-4 duration-500"
              >
                {/* User Message */}
                <div className="flex justify-end">
                  <div className="bg-blue-600 text-white px-5 py-3 rounded-2xl rounded-tr-sm max-w-[85%] shadow-md shadow-blue-900/5">
                    <p className="text-sm leading-relaxed">
                      {item.transcribed_text}
                    </p>
                  </div>
                </div>

                {/* AI Response */}
                <div className="flex justify-start">
                  <div className="flex gap-3 max-w-[90%]">
                    <div className="flex-shrink-0">
                      <DrMayaAvatar size="sm" />
                    </div>
                    <div className="bg-white dark:bg-slate-800 border border-slate-100 dark:border-slate-700 text-slate-800 dark:text-slate-200 px-5 py-4 rounded-2xl rounded-tl-sm shadow-sm">
                      <div className="text-sm leading-relaxed prose prose-sm dark:prose-invert prose-p:my-1 prose-ul:my-2 prose-ol:my-2 prose-li:my-0.5 max-w-none">
                        {renderMarkdown(item.response_text)}
                      </div>
                      {item.audio_url && (
                        <button
                          onClick={() =>
                            playingUrl === item.audio_url
                              ? stopAudio()
                              : playAudio(item.audio_url)
                          }
                          className={`flex items-center gap-2 text-xs font-bold mt-2 px-3 py-2 rounded-lg w-fit transition-colors ${
                            playingUrl === item.audio_url
                              ? "text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 bg-red-50 dark:bg-red-900/20"
                              : "text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 bg-blue-50 dark:bg-blue-900/20"
                          }`}
                        >
                          {playingUrl === item.audio_url ? (
                            <Square className="w-3 h-3 fill-current" />
                          ) : (
                            <Mic className="w-3 h-3" />
                          )}
                          {playingUrl === item.audio_url
                            ? language === "th"
                              ? "หยุดพูด"
                              : "Stop"
                            : language === "th"
                            ? "ฟังเสียงตอบ"
                            : "Listen"}
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))}

            {/* Processing State */}
            {isProcessing && (
              <div className="flex justify-start animate-in fade-in">
                <div className="flex gap-3">
                  <div className="flex-shrink-0 relative">
                    <DrMayaAvatar size="sm" />
                    <div className="absolute -bottom-1 -right-1 w-3 h-3 bg-blue-500 rounded-full animate-ping" />
                  </div>
                  <div className="bg-white dark:bg-slate-800 border border-slate-100 dark:border-slate-700 px-4 py-3 rounded-2xl rounded-tl-sm shadow-sm flex items-center gap-2">
                    <span className="text-xs text-slate-500 dark:text-slate-400 font-medium">
                      {language === "th"
                        ? "หมอมายากำลังคิด..."
                        : "Dr. Maya is thinking..."}
                    </span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      {/* Error Banner */}
      {error && (
        <div className="bg-red-50 dark:bg-red-900/20 px-4 py-2 border-t border-red-100 dark:border-red-900/30 flex items-center gap-2 text-xs font-medium text-red-600 dark:text-red-400 animate-in slide-in-from-bottom-2">
          <span className="w-4 h-4 rounded-full bg-red-100 dark:bg-red-900/50 flex items-center justify-center text-[10px]">
            !
          </span>
          {error}
        </div>
      )}

      {/* Quick Reply Example Questions */}
      <div className="px-4 py-2 bg-slate-50 dark:bg-slate-900/50 border-t border-slate-100 dark:border-slate-700 overflow-x-auto">
        <div className="flex gap-2 pb-1">
          {(language === "th"
            ? [
                "อาการเจ็บหน้าอก",
                "หัวใจเต้นผิดปกติ",
                "ดูแลสุขภาพหัวใจ",
                "ผลวิเคราะห์หมายความว่า?",
              ]
            : [
                "Chest pain symptoms",
                "Irregular heartbeat",
                "Heart health tips",
                "What does my result mean?",
              ]
          ).map((question, idx) => (
            <button
              key={idx}
              onClick={() => {
                setTextInput(question);
              }}
              disabled={isProcessing || isRecording}
              className="flex-shrink-0 px-3 py-1.5 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-full text-xs font-medium text-slate-600 dark:text-slate-300 hover:border-blue-400 hover:text-blue-600 dark:hover:border-blue-500 dark:hover:text-blue-400 transition-all disabled:opacity-50 disabled:cursor-not-allowed whitespace-nowrap"
            >
              {question}
            </button>
          ))}
        </div>
      </div>

      {/* Input Area */}
      <div className="p-4 bg-white dark:bg-slate-800 border-t border-slate-100 dark:border-slate-700">
        <div className="relative flex items-end gap-2">
          <div className="flex-1 bg-slate-100 dark:bg-slate-900 rounded-3xl flex items-center transition-all focus-within:ring-2 focus-within:ring-blue-100 dark:focus-within:ring-blue-900/30">
            <textarea
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  handleTextSubmit();
                }
              }}
              placeholder={
                language === "th" ? "พิมพ์ข้อความ..." : "Type a message..."
              }
              className="w-full bg-transparent border-none focus:ring-0 resize-none max-h-32 min-h-[48px] py-3 px-5 text-sm text-slate-900 dark:text-white placeholder-slate-400"
              rows={1}
              disabled={isRecording || isProcessing}
            />
            <div className="pr-2 flex items-center">
              {textInput.trim() ? (
                <button
                  onClick={() => handleTextSubmit()}
                  disabled={isProcessing}
                  className="p-2 m-1 bg-blue-600 text-white rounded-full hover:bg-blue-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-sm hover:shadow-md"
                >
                  <span className="text-xs font-bold px-1">Send</span>
                </button>
              ) : (
                <button
                  onClick={isRecording ? stopRecording : startRecording}
                  disabled={isProcessing}
                  className={`p-2 m-1 rounded-full transition-all ${
                    isRecording
                      ? "bg-red-500 text-white animate-pulse shadow-red-500/30 shadow-lg"
                      : "text-slate-400 hover:text-blue-600 hover:bg-white dark:hover:bg-slate-800"
                  }`}
                >
                  {isRecording ? (
                    <Square className="w-4 h-4 fill-current" />
                  ) : (
                    <Mic className="w-5 h-5" />
                  )}
                </button>
              )}
            </div>
          </div>
        </div>

        {isRecording && (
          <div className="text-center mt-2">
            <span className="text-xs font-medium text-red-500 animate-pulse flex items-center justify-center gap-1">
              <span className="w-2 h-2 bg-red-500 rounded-full" />
              Recording {formatTime(recordingTime)}
            </span>
          </div>
        )}
      </div>
    </div>
  );
};

export default CardiacZTalk;
