// @ts-nocheck
/* eslint-disable */
import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTheme } from "../context/ThemeContext";
import AnalysisView from "../components/dashboard/AnalysisView";
import {
  HeartPulse,
  Activity,
  Shield,
  Users,
  ArrowRight,
  Mic,
  MessageSquare,
  Stethoscope,
  Brain,
  Github,
  PlayCircle,
  CheckCircle2,
  Sparkles,
  Sun,
  Moon,
} from "lucide-react";

const Home = () => {
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 50);
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  const scrollToSection = (id: string) => {
    const element = document.getElementById(id);
    if (element) {
      element.scrollIntoView({ behavior: "smooth" });
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 font-sans selection:bg-blue-100 selection:text-blue-900">
      {/* Navigation */}
      <nav
        className={`fixed top-0 w-full z-50 transition-all duration-300 ${
          scrolled
            ? "bg-white/90 dark:bg-slate-900/90 backdrop-blur-xl border-b border-slate-200/50 dark:border-slate-800/50 shadow-sm py-3"
            : "bg-transparent py-5"
        }`}
      >
        <div className="container mx-auto px-6 flex justify-between items-center">
          <div
            className="flex items-center gap-2 cursor-pointer group"
            onClick={() => window.scrollTo(0, 0)}
          >
            <div className="relative">
              <div className="absolute inset-0 bg-blue-500 blur-lg opacity-20 group-hover:opacity-40 transition-opacity rounded-full"></div>
              <HeartPulse className="h-8 w-8 text-blue-600 relative z-10" />
            </div>
            <span className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-slate-900 to-slate-700 dark:from-white dark:to-slate-300">
              CardiacZ
            </span>
          </div>
          <div className="hidden md:flex items-center gap-8">
            {["About", "Features", "Demo", "Contact"].map((item) => (
              <button
                key={item}
                onClick={() => scrollToSection(item.toLowerCase())}
                className="text-sm font-medium text-slate-600 dark:text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 transition-colors relative group"
              >
                {item}
                <span className="absolute -bottom-1 left-0 w-0 h-0.5 bg-blue-600 transition-all group-hover:w-full"></span>
              </button>
            ))}
          </div>
          <div className="flex items-center gap-4">
            <button
              onClick={toggleTheme}
              className="p-2 rounded-full text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800 transition-colors"
            >
              {theme === "dark" ? (
                <Sun className="w-5 h-5" />
              ) : (
                <Moon className="w-5 h-5" />
              )}
            </button>
            <button
              onClick={() => navigate("/login")}
              className="hidden sm:block px-5 py-2.5 text-slate-600 font-medium hover:text-blue-600 transition-colors dark:text-slate-300 dark:hover:text-blue-400"
            >
              Log in
            </button>
            <button
              onClick={() => navigate("/login")}
              className="px-5 py-2.5 bg-slate-900 text-white font-medium rounded-full hover:bg-blue-600 transition-all shadow-lg shadow-slate-900/20 hover:shadow-blue-600/30 transform hover:-translate-y-0.5"
            >
              Get Started
            </button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <header className="relative pt-32 pb-32 overflow-hidden">
        {/* Background Elements */}
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-blue-100/50 via-slate-50 to-white dark:from-blue-900/20 dark:via-slate-950 dark:to-slate-900 -z-20"></div>
        <div className="absolute inset-0 bg-[url('https://grainy-gradients.vercel.app/noise.svg')] opacity-20 -z-10"></div>
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1000px] h-[600px] bg-blue-200/30 dark:bg-blue-900/20 rounded-full blur-[100px] -z-10"></div>

        <div className="container mx-auto px-6 relative z-10">
          <div className="max-w-5xl mx-auto text-center">
            <div className="inline-flex items-center gap-2 px-4 py-2 bg-white/80 dark:bg-slate-800/80 backdrop-blur-sm border border-blue-100 dark:border-blue-900 rounded-full text-sm font-medium text-blue-800 dark:text-blue-300 mb-8 shadow-sm hover:shadow-md transition-shadow cursor-default">
              <Sparkles className="w-4 h-4 text-blue-500" />
              <span className="bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent font-bold">
                APICTA 2025 Candidate
              </span>
            </div>

            <h1 className="text-5xl md:text-7xl font-bold text-slate-900 dark:text-white mb-8 tracking-tight leading-[1.1]">
              The Future of <br />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 animate-gradient-x">
                Cardiac Intelligence
              </span>
            </h1>

            <p className="text-xl text-slate-600 dark:text-slate-400 mb-12 max-w-2xl mx-auto leading-relaxed">
              A student prototype for looking at heart sounds and asking
              general heart health questions. For demonstration only.
            </p>

            <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
              <button
                onClick={() => navigate("/login")}
                className="group w-full sm:w-auto px-8 py-4 bg-blue-600 text-white font-semibold rounded-full hover:bg-blue-700 transition-all shadow-xl shadow-blue-600/20 flex items-center justify-center gap-2 transform hover:-translate-y-1"
              >
                Launch System
                <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
              </button>
              <button
                onClick={() => scrollToSection("demo")}
                className="w-full sm:w-auto px-8 py-4 bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 font-semibold rounded-full border border-slate-200 dark:border-slate-700 hover:border-blue-200 dark:hover:border-blue-700 hover:bg-blue-50/50 dark:hover:bg-slate-700 transition-all flex items-center justify-center gap-2 shadow-sm hover:shadow-md"
              >
                <PlayCircle className="w-5 h-5 text-blue-600" />
                Watch Demo
              </button>
            </div>

            {/* Stats/Trust Indicators */}
            <div className="mt-16 pt-8 border-t border-slate-200/60 dark:border-slate-800/60 grid grid-cols-2 md:grid-cols-4 gap-8">
              {[
                { label: "Status", value: "Demo" },
                { label: "Sound Analysis", value: "Rule-based" },
                { label: "Medical Use", value: "None" },
                { label: "Language Support", value: "TH/EN" },
              ].map((stat, i) => (
                <div key={i} className="flex flex-col items-center">
                  <div className="text-2xl font-bold text-slate-900 dark:text-white">
                    {stat.value}
                  </div>
                  <div className="text-sm text-slate-500 dark:text-slate-400 font-medium uppercase tracking-wider">
                    {stat.label}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </header>

      {/* About Section - Modern Card Style */}
      <section id="about" className="py-32 bg-white dark:bg-slate-900 relative">
        <div className="container mx-auto px-6">
          <div className="flex flex-col lg:flex-row items-center gap-20">
            <div className="flex-1 relative group">
              <div className="absolute -inset-4 bg-gradient-to-r from-blue-600 to-indigo-600 rounded-3xl opacity-20 blur-xl group-hover:opacity-30 transition-opacity duration-500"></div>
              <div className="relative rounded-3xl overflow-hidden shadow-2xl border border-slate-100 dark:border-slate-800">
                <img
                  src="https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?auto=format&fit=crop&q=80&w=2070"
                  alt="Medical Technology"
                  className="w-full h-[500px] object-cover transform group-hover:scale-105 transition-transform duration-700"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-slate-900/80 via-transparent to-transparent"></div>
                <div className="absolute bottom-8 left-8 text-white">
                  <div className="flex items-center gap-2 mb-2">
                    <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                    <span className="text-sm font-medium text-green-300">
                      Demo
                    </span>
                  </div>
                  <div className="text-2xl font-bold">Research Prototype</div>
                </div>
              </div>
            </div>

            <div className="flex-1">
              <div className="inline-block px-3 py-1 bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 rounded-full text-sm font-bold mb-6">
                ABOUT THE PROJECT
              </div>
              <h2 className="text-4xl font-bold text-slate-900 dark:text-white mb-6 leading-tight">
                Bridging the Gap Between <br />
                <span className="text-blue-600">Technology & Healthcare</span>
              </h2>
              <p className="text-slate-600 dark:text-slate-400 text-lg leading-relaxed mb-8">
                CardiacZ is a student prototype. It scores uploaded heart
                sounds with hand-written signal rules, and a language model
                answers general health questions. The trained sound model from
                our research is not connected to this app. It is not a medical
                device.
              </p>

              <div className="grid sm:grid-cols-2 gap-4">
                {[
                  "Rule-based Sound Scoring",
                  "Bilingual Voice Interface",
                  "Waveform Display",
                  "Patient Notes in This Browser",
                ].map((item, i) => (
                  <div
                    key={i}
                    className="flex items-center gap-3 p-3 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-100 dark:border-slate-700 hover:border-blue-200 dark:hover:border-blue-600 hover:bg-blue-50/50 dark:hover:bg-slate-700 transition-colors"
                  >
                    <CheckCircle2 className="w-5 h-5 text-blue-600 flex-shrink-0" />
                    <span className="text-slate-700 dark:text-slate-300 font-medium">
                      {item}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section - Grid Layout */}
      <section
        id="features"
        className="py-32 bg-slate-50 dark:bg-slate-950 relative overflow-hidden"
      >
        {/* Decorative blobs */}
        <div className="absolute top-0 left-0 w-full h-full overflow-hidden -z-10">
          <div className="absolute top-1/4 left-0 w-96 h-96 bg-blue-200/20 dark:bg-blue-900/10 rounded-full blur-3xl"></div>
          <div className="absolute bottom-1/4 right-0 w-96 h-96 bg-indigo-200/20 dark:bg-indigo-900/10 rounded-full blur-3xl"></div>
        </div>

        <div className="container mx-auto px-6">
          <div className="text-center mb-20">
            <h2 className="text-blue-600 font-bold tracking-wide uppercase mb-3 text-sm">
              Core Capabilities
            </h2>
            <h3 className="text-4xl md:text-5xl font-bold text-slate-900 dark:text-white mb-6">
              What You Can Try
            </h3>
            <p className="text-slate-600 dark:text-slate-400 max-w-2xl mx-auto text-lg">
              What the prototype can show today.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            <FeatureCard
              icon={<Stethoscope className="w-6 h-6 text-white" />}
              color="bg-gradient-to-br from-blue-500 to-blue-600"
              title="Heart Analysis"
              description="Hand-written signal rules score an uploaded heart sound. The labels are experimental and often wrong."
            />
            <FeatureCard
              icon={<Brain className="w-6 h-6 text-white" />}
              color="bg-gradient-to-br from-indigo-500 to-indigo-600"
              title="AI Consultation"
              description="A language model answers general heart health questions. It does not replace a doctor."
            />
            <FeatureCard
              icon={<Mic className="w-6 h-6 text-white" />}
              color="bg-gradient-to-br from-rose-500 to-rose-600"
              title="Voice Interface"
              description="Natural, hands-free interaction supporting both Thai and English languages for seamless operation."
            />
            <FeatureCard
              icon={<Users className="w-6 h-6 text-white" />}
              color="bg-gradient-to-br from-emerald-500 to-emerald-600"
              title="Patient Profiles"
              description="Example patient notes, kept unencrypted in this browser. Do not enter real patient data."
            />
          </div>
        </div>
      </section>

      {/* Demo Section - Interactive */}
      <section
        id="demo"
        className="py-32 bg-slate-900 dark:bg-black relative overflow-hidden"
      >
        <div className="absolute inset-0 bg-[url('https://grainy-gradients.vercel.app/noise.svg')] opacity-10"></div>
        <div className="absolute top-0 right-0 w-[600px] h-[600px] bg-blue-600/20 rounded-full blur-[120px] -translate-y-1/2 translate-x-1/2"></div>
        <div className="absolute bottom-0 left-0 w-[600px] h-[600px] bg-indigo-600/20 rounded-full blur-[120px] translate-y-1/2 -translate-x-1/2"></div>

        <div className="container mx-auto px-6 relative z-10">
          <div className="text-center mb-16">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-300 text-sm font-medium mb-6">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-blue-500"></span>
              </span>
              Live Interactive Demo
            </div>
            <h2 className="text-4xl md:text-5xl font-bold text-white mb-6 leading-tight">
              Try CardiacZ Analysis
            </h2>
            <p className="text-slate-400 text-lg mb-10 leading-relaxed max-w-2xl mx-auto">
              Upload a heart sound file to see its waveform and experimental
              scores, or record from your microphone to see the waveform.
            </p>
          </div>

          <div className="max-w-4xl mx-auto">
            <div className="bg-white dark:bg-slate-800 rounded-3xl p-2 shadow-2xl shadow-blue-900/20 overflow-hidden">
              <div className="bg-slate-50 dark:bg-slate-900 rounded-[20px] p-6 md:p-8">
                <AnalysisView preCheckData={null} />
              </div>
            </div>

            <div className="mt-8 flex justify-center gap-6 text-sm text-slate-500">
              <div className="flex items-center gap-2">
                <Shield className="w-4 h-4" /> No data is stored permanently
              </div>
              <div className="flex items-center gap-2">
                <Activity className="w-4 h-4" /> Not a diagnosis
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Contact Section */}
      <section id="contact" className="py-32 bg-white dark:bg-slate-900">
        <div className="container mx-auto px-6">
          <div className="max-w-4xl mx-auto text-center">
            <h2 className="text-3xl font-bold text-slate-900 dark:text-white mb-8">
              Get in Touch
            </h2>
            <p className="text-slate-600 dark:text-slate-400 mb-12 text-lg">
              Questions about the project are welcome.
            </p>

            <div className="max-w-md mx-auto">
              <a
                href="https://github.com/KingPhuripol/CardiacZ"
                target="_blank"
                rel="noopener noreferrer"
                className="flex flex-col items-center p-8 rounded-3xl bg-slate-50 dark:bg-slate-800 hover:bg-slate-900 dark:hover:bg-slate-950 border border-slate-100 dark:border-slate-700 hover:border-slate-800 dark:hover:border-slate-600 hover:shadow-xl transition-all group duration-300"
              >
                <div className="w-14 h-14 bg-white dark:bg-slate-700 rounded-2xl flex items-center justify-center shadow-sm mb-6 group-hover:scale-110 transition-transform border border-slate-100 dark:border-slate-600">
                  <Github className="w-7 h-7 text-slate-900 dark:text-white" />
                </div>
                <h3 className="font-bold text-slate-900 dark:text-white mb-2 text-lg group-hover:text-white transition-colors">
                  GitHub
                </h3>
                <p className="text-slate-500 dark:text-slate-400 group-hover:text-slate-400 transition-colors">
                  View Source Code
                </p>
              </a>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-slate-950 text-slate-400 py-16 border-t border-slate-900">
        <div className="container mx-auto px-6">
          <div className="flex flex-col md:flex-row justify-between items-center gap-8">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center">
                <HeartPulse className="h-6 w-6 text-white" />
              </div>
              <div>
                <span className="text-xl font-bold text-white block">
                  CardiacZ
                </span>
                <span className="text-xs text-slate-500">
                  Research prototype
                </span>
              </div>
            </div>

            <div className="flex gap-8 text-sm font-medium">
              <a href="#" className="hover:text-white transition-colors">
                Privacy Policy
              </a>
              <a href="#" className="hover:text-white transition-colors">
                Terms of Service
              </a>
              <a href="#" className="hover:text-white transition-colors">
                Documentation
              </a>
            </div>

            <div className="text-sm text-slate-600">
              &copy; {new Date().getFullYear()} CardiacZ System. All rights
              reserved.
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
};

const FeatureCard = ({ icon, color, title, description }) => (
  <div className="p-8 rounded-3xl bg-white dark:bg-slate-800 border border-slate-100 dark:border-slate-700 hover:border-blue-100 dark:hover:border-blue-900 hover:shadow-2xl hover:shadow-blue-900/5 transition-all duration-300 group relative overflow-hidden">
    <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-700 dark:to-slate-800 rounded-bl-full -mr-8 -mt-8 transition-transform group-hover:scale-110"></div>

    <div
      className={`w-14 h-14 ${color} rounded-2xl flex items-center justify-center shadow-lg mb-6 group-hover:scale-110 group-hover:rotate-3 transition-all duration-300 relative z-10`}
    >
      {icon}
    </div>

    <h3 className="text-xl font-bold text-slate-900 dark:text-white mb-3 relative z-10">
      {title}
    </h3>
    <p className="text-slate-600 dark:text-slate-400 leading-relaxed relative z-10">
      {description}
    </p>
  </div>
);

export default Home;
