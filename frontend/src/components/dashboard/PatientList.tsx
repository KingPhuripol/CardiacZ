// @ts-nocheck
/* eslint-disable */
import React, { useState } from "react";
import { User, HeartPulse } from "lucide-react";
import { useTranslation } from "react-i18next";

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

interface PatientProfile {
  id: string;
  name: string;
  data: PreCheckData;
  createdAt: string;
}

interface PatientListProps {
  patientProfiles: PatientProfile[];
  onSelect: (id: string) => void;
  onCreateNew: () => void;
}

const PatientList: React.FC<PatientListProps> = ({
  patientProfiles,
  onSelect,
  onCreateNew,
}) => {
  const { t } = useTranslation();

  return (
    <div className="bg-white dark:bg-slate-800 rounded-3xl shadow-sm p-1">
      <div className="p-6 flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white tracking-tight">
            Patient Directory
          </h2>
          <p className="text-slate-500 dark:text-slate-400 mt-1">
            Manage and access patient records
          </p>
        </div>
        <button
          onClick={onCreateNew}
          className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-medium transition-all shadow-lg shadow-blue-600/20 hover:shadow-blue-600/30 flex items-center gap-2"
        >
          <User className="w-4 h-4" /> Add Patient
        </button>
      </div>

      <div className="p-6 pt-2">
        {patientProfiles.length === 0 ? (
          <div className="text-center py-16 bg-slate-50 dark:bg-slate-800/50 rounded-2xl">
            <div className="inline-flex items-center justify-center w-20 h-20 bg-white dark:bg-slate-700 rounded-full mb-6 shadow-sm">
              <User className="w-10 h-10 text-slate-300" />
            </div>
            <h3 className="text-xl font-bold text-slate-900 dark:text-white mb-2">
              No patients found
            </h3>
            <p className="text-slate-500 dark:text-slate-400 mb-8 max-w-sm mx-auto">
              Get started by adding a new patient to the system. Your patient
              records will appear here.
            </p>
            <button
              onClick={onCreateNew}
              className="px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-medium transition-all shadow-lg shadow-blue-600/20"
            >
              Create First Patient
            </button>
          </div>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {patientProfiles.map((p) => (
              <div
                key={p.id}
                className="group bg-slate-50 dark:bg-slate-700/30 rounded-2xl p-6 hover:bg-white dark:hover:bg-slate-700 hover:shadow-xl hover:shadow-slate-200/50 dark:hover:shadow-none transition-all duration-300 cursor-pointer border border-transparent hover:border-slate-100 dark:hover:border-slate-600"
                onClick={() => onSelect(p.id)}
              >
                <div className="flex items-start justify-between mb-6">
                  <div className="p-3 bg-white dark:bg-slate-800 rounded-xl shadow-sm group-hover:scale-110 transition-transform duration-300">
                    <User className="w-6 h-6 text-blue-600 dark:text-blue-400" />
                  </div>
                  <span className="text-xs font-medium text-slate-400 bg-white dark:bg-slate-800 px-2 py-1 rounded-full">
                    {new Date(p.createdAt).toLocaleDateString()}
                  </span>
                </div>
                <h3 className="text-xl font-bold text-slate-900 dark:text-white mb-1 group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">
                  {p.name}
                </h3>
                <div className="text-sm text-slate-500 dark:text-slate-400 mb-6">
                  ID: {p.id.slice(0, 8).toUpperCase()}
                </div>
                <button className="w-full py-3 bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 rounded-xl text-sm font-bold group-hover:bg-blue-600 group-hover:text-white transition-all shadow-sm">
                  View Record
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default PatientList;
