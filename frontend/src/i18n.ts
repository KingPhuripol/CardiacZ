// Simple mock i18n for English-only interface
const mockTranslation = (key: string, _options?: any) => {
  const translations: Record<string, string> = {
    // Navigation and main interface
    services: "Services",
    about: "About",
    contact: "Contact",
    tagline: "AI-Powered Heart Sound Analysis",

    // Core application
    welcome_title: "CardiacZ - Advanced Heart Analysis",
    welcome_subtitle:
      "AI-Powered Heart Sound Analysis for Better Cardiac Health",
    analysis_title: "Heart Sound Analysis",
    analysis_desc: "Analyze abnormal heart sounds with AI",
    monitoring_title: "Health Monitoring",
    monitoring_desc: "Continuous health monitoring and tracking",
    consultation_title: "AI Consultation",
    consultation_desc: "Get expert medical consultation",

    // Conditions
    normal: "Normal",
    murmur: "Heart Murmur",
    extrastole: "Extrasystole",
    artifact: "Artifact",
    extrahls: "Extra Heart Sounds",

    // Condition descriptions
    condition_normal_desc: "Normal heart rhythm detected",
    condition_murmur_desc:
      "Heart murmur detected - requires medical evaluation",
    condition_extrastole_desc: "Irregular heartbeat detected",
    condition_artifact_desc: "Audio quality issue detected",
    condition_extrahls_desc: "Extra heart sounds detected",

    // Analysis
    analyzing: "Analyzing heart sound...",
    analysis_complete: "Analysis Complete",
    confidence: "Confidence",
    recommendations: "Recommendations",
    explanation: "Explanation",

    // Chat
    chat_title: "AI Health Consultation",
    chat_placeholder: "Ask about your heart health...",
    send: "Send",

    // Navigation
    back: "Back",
    next: "Next",
    save: "Save",
    cancel: "Cancel",

    // Voice
    voice_title: "Voice Consultation",
    start_recording: "Start Recording",
    stop_recording: "Stop Recording",
    listening: "Listening...",
    processing: "Processing...",

    // Patient
    patient_name: "Patient Name",
    patient_age: "Age",
    patient_gender: "Gender",
    male: "Male",
    female: "Female",

    // Common
    loading: "Loading...",
    error: "Error",
    success: "Success",
    warning: "Warning",
    info: "Information",

    // Assistant (Chat) UI
    assistant_header: "AI Health Assistant",
    assistant_tagline: "Ask about heart health, symptoms, risks, and care",
    faq: "Quick questions",
    q_food: "What foods are good for heart health?",
    q_exercise: "What exercises are safe for my heart?",
    q_murmur: "What does a heart murmur mean?",
    q_symptoms: "Which symptoms should I watch for?",
    q_stress: "How does stress affect the heart?",
    q_self_check: "How can I self-check my heart health?",
    clear_chat: "Clear chat",
    type_your_question: "Type your question...",
    powered_by: "Powered by CardiacZ AI",
    initial_bot_message:
      "Hello! I'm your AI assistant for heart health. Ask me about symptoms, risks, lifestyle, or your recent analysis.",
    cardiac_specialist: "Cardiac Specialist",
    ai_expert: "AI Expert",
    tap_to_ask: "Tap to ask",
    you: "You",
    sending: "Sending...",

    // PreCheck (Patient Info)
    precheck_subtitle: "Please fill in basic information for accurate analysis",
    personal_info: "Personal Information",
    required_fields: "Required fields *",
    name_label: "Name *",
    gender_label: "Gender *",
    birth_label: "Birth Month/Year *",
    month_year_placeholder: "Month / Year",
    age_auto_note: "Age will be calculated automatically",
    blood_type_label: "Blood Type *",
    select_blood_type: "Select blood type",
    weight_kg_label: "Weight (kg)",
    weight_placeholder: "Enter weight",
    unit_kg: "kg",
    height_cm_label: "Height (cm)",
    height_placeholder: "Enter height",
    unit_cm: "cm",
    clinical_info_title: "Clinical Information",
    disease_search_placeholder: "Search conditions...",
    no_comorbidities: "No comorbidities",
    other_condition: "Other condition",
    current_medications_label: "Current medications",
    medications_placeholder: "Specify medications and dosages",
    medications_helper: "Up to 200 characters",
    additional_notes_label: "Additional clinical notes",
    add_note_placeholder: "Add a note and press Enter",
    clear_form: "Clear form",
    save_patient_info: "Save Patient Information",

    // Results / Reports
    recommendations_subtitle: "Personalized guidance based on your result",
    no_description: "No description available",

    // Analysis Results (CardiacZ Check)
    result_header_title: "Heart Sound Analysis Results",
    result_header_subtitle:
      "Your AI-powered heart analysis results are shown below",
    view_distribution: "View Probability Chart",
    view_report: "View Detailed Report",
    probability_distribution_title: "Probability Breakdown for Each Condition",

    // Conditions (6-class system)
    condition_normal: "Normal Heart Sound",
    condition_murmur: "Heart Murmur",
    condition_mitral_stenosis: "Mitral Stenosis",
    condition_aortic_stenosis: "Aortic Stenosis",
    condition_tachycardia: "Tachycardia (Fast Heart Rate)",
    condition_bradycardia: "Bradycardia (Slow Heart Rate)",

    // Confidence levels
    confidence_high: "High Confidence",
    confidence_medium: "Medium Confidence",
    confidence_low: "Low Confidence",
    confidence_high_desc:
      "AI is highly confident in this result. Please consult a doctor for further evaluation.",
    confidence_medium_desc:
      "AI has moderate confidence in this result. Consider retesting or consulting a doctor.",
    confidence_low_desc:
      "AI has low confidence in this result. Please retest with clearer audio quality.",

    // Information tabs
    understanding_title: "Learn More",
    tab_confidence: "Confidence",
    tab_conditions: "Conditions",
    tab_next_steps: "Next Steps",

    // Recommendations for each condition
    murmur_rec_1: "Schedule cardiac evaluation with a cardiologist",
    murmur_rec_2: "Consider echocardiogram if recommended by doctor",
    murmur_rec_3: "Monitor for symptoms like fatigue or shortness of breath",
    murmur_rec_4: "Avoid strenuous activities until cleared by physician",

    // Next steps
    murmur_action: "Consult with cardiologist within 2-4 weeks",

    // Medical disclaimer
    medical_disclaimer_title: "Medical Disclaimer",
    medical_disclaimer_text:
      "This analysis is for informational purposes only and cannot replace professional medical diagnosis. Please consult a healthcare provider for accurate medical evaluation.",

    // Additional analysis information
    detailed_report_title: "Comprehensive Analysis Report",
    preliminary_diagnosis: "Primary Finding",
    statistical_summary: "Statistical Summary",
    analysis_metadata: "Analysis Details",
    audio_quality: "Audio Quality",
    processing_time: "Processing Time",
    algorithm_version: "AI Model Version",
    total_conditions_analyzed: "Conditions Analyzed",
    risk_assessment: "Risk Assessment",
    clinical_significance: "Clinical Significance",

    // Additional recommendations
    normal_rec_1: "Continue regular check-ups with your healthcare provider",
    normal_rec_2: "Maintain a heart-healthy lifestyle with regular exercise",
    normal_rec_3: "Monitor for any changes in symptoms or heart rhythm",
    normal_rec_4: "Follow a balanced diet low in sodium and saturated fats",
    normal_action: "Schedule routine cardiac screening annually",

    extrahls_rec_1: "Consult a cardiologist for further evaluation",
    extrahls_rec_2: "Consider echocardiogram or stress testing",
    extrahls_rec_3: "Monitor symptoms like chest pain or shortness of breath",
    extrahls_action: "Schedule cardiology appointment within 4-6 weeks",

    artifact_rec_1: "Ensure quiet environment for better recording quality",
    artifact_rec_2: "Use proper microphone placement over heart areas",
    artifact_action: "Retake recording with improved audio conditions",

    extrastole_rec_1: "Monitor frequency and pattern of irregular beats",
    extrastole_rec_2: "Avoid excessive caffeine and stress triggers",
    extrastole_rec_3: "Consider Holter monitor if symptoms persist",
    extrastole_action: "Consult cardiologist if episodes increase",

    // Analysis quality indicators
    quality_excellent: "Excellent",
    quality_good: "Good",
    quality_fair: "Fair",
    quality_poor: "Poor",
    next_step: "Recommended Action",
    tooltip_label_probability: "Probability",

    // New condition descriptions for 6-class system
    condition_tachycardia_desc: "Fast heart rate detected - above normal range",
    condition_bradycardia_desc: "Slow heart rate detected - below normal range",
    condition_mitral_stenosis_desc: "Potential mitral valve narrowing detected",
    condition_aortic_stenosis_desc: "Potential aortic valve narrowing detected",

    // Tabs
    "Pre-CardiacZ": "Pre-CardiacZ",
    "CardiacZ-Check": "CardiacZ-Check",
    "CardiacZ-Chat": "CardiacZ-Chat",
    "CardiacZ-Talk": "CardiacZ-Talk",
  };

  return translations[key] || key;
};

// Mock useTranslation hook
export const useTranslation = () => ({
  t: mockTranslation as (key: string, options?: any) => string,
  i18n: {
    language: "en",
    changeLanguage: () => {},
    languages: ["en"],
  },
});

export default {
  language: "en",
  changeLanguage: () => {},
  languages: ["en"],
};
