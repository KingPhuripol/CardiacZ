// @ts-nocheck
/* eslint-disable */
import React from "react";
import CardiacZTalk from "../CardiacZTalk";

interface TalkViewProps {
  patientName: string;
  diagnosis?: string;
  confidence?: number;
  patientData?: any;
}

const TalkView: React.FC<TalkViewProps> = ({
  patientName,
  diagnosis,
  confidence,
  patientData,
}) => {
  return (
    <div className="h-[600px] bg-white dark:bg-slate-800 rounded-3xl shadow-sm overflow-hidden">
      <CardiacZTalk
        theme="light" // Force light or handle theme context later
        context={{
          diagnosis: diagnosis,
          confidence: confidence,
          patient: {
            name: patientName,
            ...patientData,
          },
        }}
      />
    </div>
  );
};

export default TalkView;
