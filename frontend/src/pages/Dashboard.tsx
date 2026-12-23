// @ts-nocheck
/* eslint-disable */
import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import {
  LayoutDashboard,
  Users,
  Activity,
  MessageSquare,
  LogOut,
  Menu,
  X,
  Sun,
  Moon,
  Sparkles,
} from "lucide-react";
import PatientList from "../components/dashboard/PatientList";
import PreCheckForm from "../components/dashboard/PreCheckForm";
import AnalysisView from "../components/dashboard/AnalysisView";
import TalkView from "../components/dashboard/TalkView";
import DrMayaAvatar from "../components/DrMayaAvatar";

// --- Types ---
interface PatientProfile {
  id: string;
  name: string;
  data: any;
  createdAt: string;
}

const Dashboard = () => {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState<"patients" | "analysis" | "talk">(
    "patients"
  );
  const [selectedPatientId, setSelectedPatientId] = useState<string | null>(
    null
  );
  // Sidebar closed by default on mobile, open on desktop
  const [isSidebarOpen, setIsSidebarOpen] = useState(() => {
    return typeof window !== "undefined" && window.innerWidth >= 1024;
  });

  // State for patients
  const [patientProfiles, setPatientProfiles] = useState<PatientProfile[]>(
    () => {
      try {
        return JSON.parse(localStorage.getItem("patientProfiles") || "[]");
      } catch {
        return [];
      }
    }
  );

  // Persist patients
  useEffect(() => {
    localStorage.setItem("patientProfiles", JSON.stringify(patientProfiles));
  }, [patientProfiles]);

  const selectedPatient = patientProfiles.find(
    (p) => p.id === selectedPatientId
  );

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const handleCreatePatient = (name: string, data: any) => {
    const newProfile: PatientProfile = {
      id: Date.now().toString(36),
      name,
      data,
      createdAt: new Date().toISOString(),
    };
    setPatientProfiles((prev) => [...prev, newProfile]);
    setSelectedPatientId(newProfile.id);
    setActiveTab("analysis"); // Go to analysis after creation
  };

  // Render Content
  const renderContent = () => {
    if (!selectedPatient && activeTab !== "patients") {
      return (
        <div className="flex flex-col items-center justify-center h-full text-slate-500">
          <Users className="w-16 h-16 mb-4 opacity-20" />
          <p>Please select a patient from the directory first.</p>
          <button
            onClick={() => setActiveTab("patients")}
            className="mt-4 text-blue-600 hover:underline"
          >
            Go to Patient Directory
          </button>
        </div>
      );
    }

    switch (activeTab) {
      case "patients":
        if (selectedPatientId === "new") {
          return (
            <PreCheckForm
              onComplete={handleCreatePatient}
              onCancel={() => setSelectedPatientId(null)}
            />
          );
        }
        return (
          <PatientList
            patientProfiles={patientProfiles}
            onSelect={(id) => {
              setSelectedPatientId(id);
              setActiveTab("analysis");
            }}
            onCreateNew={() => setSelectedPatientId("new")}
          />
        );
      case "analysis":
        return <AnalysisView preCheckData={selectedPatient?.data} />;
      case "talk":
        return (
          <TalkView
            patientName={selectedPatient?.name || ""}
            patientData={selectedPatient?.data}
          />
        );
      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900 flex font-sans text-slate-900 dark:text-white">
      {/* Mobile Overlay */}
      {isSidebarOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40 lg:hidden transition-opacity duration-300"
          onClick={() => setIsSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 bg-slate-900 text-white transform transition-transform duration-300 ease-in-out ${
          isSidebarOpen ? "translate-x-0" : "-translate-x-full"
        } lg:relative lg:translate-x-0`}
      >
        <div className="h-full flex flex-col">
          {/* Sidebar Header with Close Button for Mobile */}
          <div className="p-6 border-b border-slate-800 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Activity className="w-8 h-8 text-blue-500" />
              <span className="text-xl font-bold">CardiacZ Pro</span>
            </div>
            {/* Close button for mobile */}
            <button
              onClick={() => setIsSidebarOpen(false)}
              className="lg:hidden p-1.5 text-slate-400 hover:text-white hover:bg-slate-800 rounded-lg transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          <nav className="flex-1 p-4 space-y-2">
            <SidebarItem
              icon={<Users />}
              label="Patients"
              active={activeTab === "patients"}
              onClick={() => {
                setSelectedPatientId(null);
                setActiveTab("patients");
                setIsSidebarOpen(false); // Close sidebar on mobile after selection
              }}
            />
            <SidebarItem
              icon={<Activity />}
              label="Analysis"
              active={activeTab === "analysis"}
              onClick={() => {
                setActiveTab("analysis");
                setIsSidebarOpen(false); // Close sidebar on mobile after selection
              }}
              disabled={!selectedPatient}
            />
            <SidebarItem
              icon={<MessageSquare />}
              label="Consultation"
              active={activeTab === "talk"}
              onClick={() => {
                setActiveTab("talk");
                setIsSidebarOpen(false); // Close sidebar on mobile after selection
              }}
              disabled={!selectedPatient}
            />
          </nav>

          <div className="p-4 border-t border-slate-800 space-y-4">
            {/* Dr. Maya Assistant Widget */}
            <div
              onClick={() => {
                if (selectedPatient) {
                  setActiveTab("talk");
                  setIsSidebarOpen(false);
                }
              }}
              className={`flex items-center gap-3 px-4 py-3 rounded-xl bg-gradient-to-r from-pink-500/10 to-purple-500/10 border border-pink-500/20 cursor-pointer hover:bg-pink-500/20 transition-all group ${
                !selectedPatient ? "opacity-50 pointer-events-none" : ""
              }`}
            >
              <div className="relative">
                <DrMayaAvatar size="sm" className="border-pink-400" />
                <div className="absolute -bottom-1 -right-1 bg-green-500 w-2.5 h-2.5 rounded-full border-2 border-slate-900"></div>
              </div>
              <div className="flex-1 overflow-hidden">
                <p className="text-sm font-bold text-pink-200 group-hover:text-pink-100">
                  Dr. Maya
                </p>
                <p className="text-xs text-pink-300/70 truncate">
                  AI Assistant Online
                </p>
              </div>
              <Sparkles className="w-4 h-4 text-pink-400" />
            </div>

            <div className="flex items-center gap-3 px-4 py-3 rounded-lg bg-slate-800/50">
              <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center text-sm font-bold">
                DR
              </div>
              <div className="flex-1 overflow-hidden">
                <p className="text-sm font-medium truncate">Dr. {user}</p>
                <p className="text-xs text-slate-400">Cardiologist</p>
              </div>
            </div>
            <button
              onClick={handleLogout}
              className="w-full flex items-center gap-3 px-4 py-2 text-slate-400 hover:text-white hover:bg-slate-800 rounded-lg transition-colors"
            >
              <LogOut className="w-5 h-5" />
              <span>Sign Out</span>
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Top Bar */}
        <header className="bg-white/80 dark:bg-slate-800/80 backdrop-blur-md h-16 flex items-center justify-between px-6 lg:px-8 sticky top-0 z-40">
          <button
            onClick={() => setIsSidebarOpen(!isSidebarOpen)}
            className="lg:hidden p-2 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700 rounded-lg"
          >
            {isSidebarOpen ? <X /> : <Menu />}
          </button>

          <div className="flex items-center gap-4 ml-auto">
            <button
              onClick={toggleTheme}
              className="p-2 rounded-lg text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-700 transition-colors"
              aria-label="Toggle theme"
            >
              {theme === "dark" ? (
                <Sun className="w-5 h-5" />
              ) : (
                <Moon className="w-5 h-5" />
              )}
            </button>

            {selectedPatient && (
              <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 rounded-full text-sm font-medium border border-blue-100 dark:border-blue-800">
                <Users className="w-4 h-4" />
                Current Patient: {selectedPatient.name}
              </div>
            )}
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-auto p-6 lg:p-8">
          <div className="max-w-7xl mx-auto">{renderContent()}</div>
        </main>
      </div>
    </div>
  );
};

const SidebarItem = ({ icon, label, active, onClick, disabled }) => (
  <button
    onClick={onClick}
    disabled={disabled}
    className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all ${
      active
        ? "bg-blue-600 text-white shadow-lg shadow-blue-900/20"
        : disabled
        ? "text-slate-600 cursor-not-allowed opacity-50"
        : "text-slate-400 hover:text-white hover:bg-slate-800"
    }`}
  >
    {React.cloneElement(icon, { className: "w-5 h-5" })}
    <span className="font-medium">{label}</span>
  </button>
);

export default Dashboard;
