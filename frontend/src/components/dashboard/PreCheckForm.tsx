// @ts-nocheck
/* eslint-disable */
import React, { useState } from "react";
import { useTranslation } from "react-i18next";
import { Trash2, Save } from "lucide-react";

interface PreCheckData {
  age: string;
  gender: string;
  birthMonthYear?: string;
  bloodType?: string;
  weightKg?: string;
  heightCm?: string;
  symptoms: string[];
  medicalHistory: string[];
  riskFactors: string[];
  currentMedications: string;
  additionalInfo: string;
}

interface PreCheckFormProps {
  onComplete: (name: string, data: PreCheckData) => void;
  onCancel?: () => void;
  initialName?: string;
  initialData?: PreCheckData | null;
}

const PreCheckForm: React.FC<PreCheckFormProps> = ({
  onComplete,
  onCancel,
  initialName = "",
  initialData = null,
}) => {
  const { t } = useTranslation();
  const [patientName, setPatientName] = useState(initialName);
  const [formData, setFormData] = useState<PreCheckData>(
    initialData || {
      age: "",
      gender: "",
      birthMonthYear: "",
      bloodType: "",
      weightKg: "",
      heightCm: "",
      symptoms: [],
      medicalHistory: [],
      riskFactors: [],
      currentMedications: "",
      additionalInfo: "",
    }
  );

  const computeAgeFromMonthYear = (ym?: string): string => {
    if (!ym) return "";
    const [yearStr, monthStr] = ym.split("-");
    const y = parseInt(yearStr, 10);
    const m = parseInt(monthStr, 10) - 1;
    if (isNaN(y) || isNaN(m)) return "";
    const dob = new Date(y, m, 15);
    const now = new Date();
    let age = now.getFullYear() - dob.getFullYear();
    const hasHadBirthday =
      now.getMonth() > dob.getMonth() ||
      (now.getMonth() === dob.getMonth() && now.getDate() >= dob.getDate());
    if (!hasHadBirthday) age -= 1;
    return age >= 0 && age <= 120 ? String(age) : "";
  };

  const isFormValid =
    patientName && formData.gender && (formData.age || formData.birthMonthYear);

  return (
    <div className="bg-white dark:bg-slate-800 rounded-3xl shadow-sm p-1">
      <div className="p-8 pb-0">
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white tracking-tight">
          Patient Registration
        </h2>
        <p className="text-slate-500 dark:text-slate-400 mt-1">
          Enter patient demographics and clinical history
        </p>
      </div>

      <div className="p-8 space-y-10">
        {/* Personal Info Section */}
        <section>
          <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-6 flex items-center gap-2">
            <span className="w-1 h-6 bg-blue-600 rounded-full"></span>
            Personal Information
          </h3>
          <div className="grid md:grid-cols-2 gap-8">
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-3">
                Full Name <span className="text-red-500">*</span>
              </label>
              <input
                value={patientName}
                onChange={(e) => setPatientName(e.target.value)}
                className="w-full px-5 py-3 bg-slate-50 dark:bg-slate-700/50 border-none rounded-xl focus:ring-2 focus:ring-blue-500 outline-none transition-all text-slate-900 dark:text-white placeholder-slate-400"
                placeholder="Enter patient name"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-3">
                Gender <span className="text-red-500">*</span>
              </label>
              <div className="flex gap-4">
                <label
                  className={`flex-1 flex items-center justify-center gap-3 p-3 rounded-xl cursor-pointer transition-all ${
                    formData.gender === "male"
                      ? "bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 ring-2 ring-blue-500"
                      : "bg-slate-50 dark:bg-slate-700/50 text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-700"
                  }`}
                >
                  <input
                    type="radio"
                    name="gender"
                    checked={formData.gender === "male"}
                    onChange={() =>
                      setFormData((p) => ({ ...p, gender: "male" }))
                    }
                    className="hidden"
                  />
                  <span className="font-medium">Male</span>
                </label>
                <label
                  className={`flex-1 flex items-center justify-center gap-3 p-3 rounded-xl cursor-pointer transition-all ${
                    formData.gender === "female"
                      ? "bg-pink-50 dark:bg-pink-900/30 text-pink-700 dark:text-pink-300 ring-2 ring-pink-500"
                      : "bg-slate-50 dark:bg-slate-700/50 text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-700"
                  }`}
                >
                  <input
                    type="radio"
                    name="gender"
                    checked={formData.gender === "female"}
                    onChange={() =>
                      setFormData((p) => ({ ...p, gender: "female" }))
                    }
                    className="hidden"
                  />
                  <span className="font-medium">Female</span>
                </label>
              </div>
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-3">
                Date of Birth <span className="text-red-500">*</span>
              </label>
              <input
                type="month"
                value={formData.birthMonthYear || ""}
                onChange={(e) => {
                  const val = e.target.value;
                  setFormData((p) => ({
                    ...p,
                    birthMonthYear: val,
                    age: computeAgeFromMonthYear(val),
                  }));
                }}
                className="w-full px-5 py-3 bg-slate-50 dark:bg-slate-700/50 border-none rounded-xl focus:ring-2 focus:ring-blue-500 outline-none text-slate-900 dark:text-white"
              />
              {formData.age && (
                <p className="text-xs font-medium text-blue-600 dark:text-blue-400 mt-2 ml-1">
                  Calculated Age: {formData.age} years
                </p>
              )}
            </div>
          </div>
        </section>

        {/* Clinical Info Section */}
        <section>
          <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-6 flex items-center gap-2">
            <span className="w-1 h-6 bg-emerald-500 rounded-full"></span>
            Clinical History (Optional)
          </h3>
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-3">
                Medical Conditions
              </label>
              <div className="flex flex-wrap gap-3">
                {[
                  "Hypertension",
                  "Diabetes",
                  "Arrhythmia",
                  "Coronary Artery Disease",
                  "Heart Failure",
                ].map((condition) => (
                  <button
                    key={condition}
                    type="button"
                    onClick={() => {
                      const exists =
                        formData.medicalHistory.includes(condition);
                      setFormData((p) => ({
                        ...p,
                        medicalHistory: exists
                          ? p.medicalHistory.filter((c) => c !== condition)
                          : [...p.medicalHistory, condition],
                      }));
                    }}
                    className={`px-4 py-2 rounded-xl text-sm font-medium transition-all ${
                      formData.medicalHistory.includes(condition)
                        ? "bg-blue-600 text-white shadow-lg shadow-blue-600/20"
                        : "bg-slate-50 dark:bg-slate-700/50 text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-700"
                    }`}
                  >
                    {condition}
                  </button>
                ))}
              </div>
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-3">
                Additional Notes
              </label>
              <textarea
                value={formData.additionalInfo}
                onChange={(e) =>
                  setFormData((p) => ({ ...p, additionalInfo: e.target.value }))
                }
                className="w-full px-5 py-3 bg-slate-50 dark:bg-slate-700/50 border-none rounded-xl focus:ring-2 focus:ring-blue-500 outline-none h-32 resize-none text-slate-900 dark:text-white placeholder-slate-400"
                placeholder="Enter any other relevant medical information..."
              />
            </div>
          </div>
        </section>

        <div className="flex justify-end gap-4 pt-6">
          {onCancel && (
            <button
              onClick={onCancel}
              className="px-8 py-3 text-slate-600 hover:bg-slate-50 dark:text-slate-300 dark:hover:bg-slate-800 rounded-xl font-medium transition-colors"
            >
              Cancel
            </button>
          )}
          <button
            onClick={() => onComplete(patientName || "Patient", formData)}
            disabled={!isFormValid}
            className={`px-8 py-3 bg-blue-600 text-white rounded-xl font-bold flex items-center gap-2 transition-all ${
              isFormValid
                ? "hover:bg-blue-700 shadow-lg shadow-blue-600/20 hover:shadow-blue-600/30 transform hover:-translate-y-0.5"
                : "opacity-50 cursor-not-allowed"
            }`}
          >
            <Save className="w-5 h-5" />
            Save Patient Record
          </button>
        </div>
      </div>
    </div>
  );
};

export default PreCheckForm;
