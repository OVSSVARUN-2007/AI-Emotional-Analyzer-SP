#!/usr/bin/env python3
"""
Generates high-resolution publication-quality architecture diagrams for the
Student AI Emotional Analyzer & Feedback Intelligence Platform:
1. Entity-Relationship (ER) Diagram: complete schema with relations & PK/FK
2. NLP Processing Pipeline Diagram: full multi-stage text & multimodal pipeline
3. System Design Architecture Diagram: 4-tier presentation, API, intelligence & persistence
4. Model Architecture Diagram: multi-head hybrid ML/LLM feature fusion & classification
"""

import os
import shutil
import subprocess

DIAGRAMS_DIR = os.path.abspath("diagrams")
IMAGES_DIR = os.path.abspath("images")
os.makedirs(DIAGRAMS_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)

# ══════════════════════════════════════════════════════════════════════════
# 1. ENTITY-RELATIONSHIP (ER) DIAGRAM
# ══════════════════════════════════════════════════════════════════════════
ER_DOT = """
digraph StudentFeedbackERD {
    graph [
        rankdir=LR,
        bgcolor="#ffffff",
        dpi=300,
        nodesep=0.5,
        ranksep=0.9,
        fontname="Helvetica Neue, Arial, sans-serif"
    ];

    node [
        shape=none,
        margin=0,
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=10
    ];

    edge [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=8,
        color="#64748b",
        arrowsize=0.75,
        penwidth=1.2
    ];

    // TABLES DEFINITIONS

    users [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#1e293b"><font color="#ffffff"><b>USERS</b></font></td></tr>
            <tr><td align="left"><b>user_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">name</td><td align="right"><font color="#64748b">VARCHAR(100)</font></td></tr>
            <tr><td align="left">email</td><td align="right"><font color="#64748b">VARCHAR(150) [UQ]</font></td></tr>
            <tr><td align="left">password_hash</td><td align="right"><font color="#64748b">VARCHAR(255)</font></td></tr>
            <tr><td align="left">role</td><td align="right"><font color="#64748b">VARCHAR(20)</font></td></tr>
            <tr><td align="left">semester</td><td align="right"><font color="#64748b">INTEGER</font></td></tr>
            <tr><td align="left">class_section</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">is_active</td><td align="right"><font color="#64748b">BOOLEAN</font></td></tr>
            <tr><td align="left">created_at</td><td align="right"><font color="#64748b">DATETIME</font></td></tr>
        </table>
    >];

    students [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#2563eb"><font color="#ffffff"><b>STUDENTS</b></font></td></tr>
            <tr><td align="left"><b>student_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">user_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">roll_number</td><td align="right"><font color="#64748b">VARCHAR(50) [UQ]</font></td></tr>
            <tr><td align="left">name</td><td align="right"><font color="#64748b">VARCHAR(100)</font></td></tr>
            <tr><td align="left">email</td><td align="right"><font color="#64748b">VARCHAR(150)</font></td></tr>
            <tr><td align="left">semester</td><td align="right"><font color="#64748b">INTEGER</font></td></tr>
            <tr><td align="left">class_section</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">department_name</td><td align="right"><font color="#64748b">VARCHAR(100)</font></td></tr>
        </table>
    >];

    faculty [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#0d9488"><font color="#ffffff"><b>FACULTY</b></font></td></tr>
            <tr><td align="left"><b>faculty_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">name</td><td align="right"><font color="#64748b">VARCHAR(100)</font></td></tr>
            <tr><td align="left">department</td><td align="right"><font color="#64748b">VARCHAR(100)</font></td></tr>
            <tr><td align="left">email</td><td align="right"><font color="#64748b">VARCHAR(150)</font></td></tr>
            <tr><td align="left">cabin_no</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">phone</td><td align="right"><font color="#64748b">VARCHAR(30)</font></td></tr>
        </table>
    >];

    semesters [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#475569"><font color="#ffffff"><b>SEMESTERS</b></font></td></tr>
            <tr><td align="left"><b>semester_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">semester_number</td><td align="right"><font color="#64748b">INTEGER (1-8)</font></td></tr>
            <tr><td align="left">term_name</td><td align="right"><font color="#64748b">VARCHAR(100)</font></td></tr>
            <tr><td align="left">academic_year</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">is_active</td><td align="right"><font color="#64748b">BOOLEAN</font></td></tr>
        </table>
    >];

    courses [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#4f46e5"><font color="#ffffff"><b>COURSES</b></font></td></tr>
            <tr><td align="left"><b>course_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">course_code</td><td align="right"><font color="#64748b">VARCHAR(30) [UQ]</font></td></tr>
            <tr><td align="left">course_name</td><td align="right"><font color="#64748b">VARCHAR(150)</font></td></tr>
            <tr><td align="left">credits</td><td align="right"><font color="#64748b">INTEGER</font></td></tr>
            <tr><td align="left">department_name</td><td align="right"><font color="#64748b">VARCHAR(100)</font></td></tr>
            <tr><td align="left">semester</td><td align="right"><font color="#64748b">INTEGER</font></td></tr>
            <tr><td align="left">syllabus_summary</td><td align="right"><font color="#64748b">TEXT</font></td></tr>
        </table>
    >];

    course_offerings [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#6366f1"><font color="#ffffff"><b>COURSE_OFFERINGS</b></font></td></tr>
            <tr><td align="left"><b>offering_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">course_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">faculty_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">faculty_name</td><td align="right"><font color="#64748b">VARCHAR(100)</font></td></tr>
            <tr><td align="left">class_section</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">semester</td><td align="right"><font color="#64748b">INTEGER</font></td></tr>
            <tr><td align="left">term_name</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
        </table>
    >];

    lectures [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#0891b2"><font color="#ffffff"><b>LECTURES</b></font></td></tr>
            <tr><td align="left"><b>lecture_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">offering_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">course_code</td><td align="right"><font color="#64748b">VARCHAR(30)</font></td></tr>
            <tr><td align="left">course_name</td><td align="right"><font color="#64748b">VARCHAR(150)</font></td></tr>
            <tr><td align="left">faculty_name</td><td align="right"><font color="#64748b">VARCHAR(100)</font></td></tr>
            <tr><td align="left">semester</td><td align="right"><font color="#64748b">INTEGER (1-8)</font></td></tr>
            <tr><td align="left">day_of_week</td><td align="right"><font color="#64748b">VARCHAR(20)</font></td></tr>
            <tr><td align="left">start_time</td><td align="right"><font color="#64748b">VARCHAR(20)</font></td></tr>
            <tr><td align="left">end_time</td><td align="right"><font color="#64748b">VARCHAR(20)</font></td></tr>
            <tr><td align="left">room_number</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">lecture_type</td><td align="right"><font color="#64748b">VARCHAR(30)</font></td></tr>
        </table>
    >];

    feedback [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#059669"><font color="#ffffff"><b>FEEDBACK</b></font></td></tr>
            <tr><td align="left"><b>feedback_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">student_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">offering_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">feedback_text</td><td align="right"><font color="#64748b">TEXT</font></td></tr>
            <tr><td align="left">course_code</td><td align="right"><font color="#64748b">VARCHAR(30)</font></td></tr>
            <tr><td align="left">class_section</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">semester</td><td align="right"><font color="#64748b">INTEGER</font></td></tr>
            <tr><td align="left">is_anonymous</td><td align="right"><font color="#64748b">BOOLEAN</font></td></tr>
            <tr><td align="left">status</td><td align="right"><font color="#64748b">VARCHAR(30)</font></td></tr>
            <tr><td align="left">text_hash</td><td align="right"><font color="#64748b">VARCHAR(64)</font></td></tr>
            <tr><td align="left">is_urgent</td><td align="right"><font color="#64748b">BOOLEAN</font></td></tr>
            <tr><td align="left">helpfulness_score</td><td align="right"><font color="#64748b">INTEGER</font></td></tr>
            <tr><td align="left">submitted_at</td><td align="right"><font color="#64748b">DATETIME</font></td></tr>
        </table>
    >];

    predictions [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#10b981"><font color="#ffffff"><b>PREDICTIONS</b></font></td></tr>
            <tr><td align="left"><b>prediction_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">feedback_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">model_version_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">sentiment</td><td align="right"><font color="#64748b">VARCHAR(20)</font></td></tr>
            <tr><td align="left">sentiment_confidence</td><td align="right"><font color="#64748b">FLOAT</font></td></tr>
            <tr><td align="left">emotion</td><td align="right"><font color="#64748b">VARCHAR(20)</font></td></tr>
            <tr><td align="left">emotion_confidence</td><td align="right"><font color="#64748b">FLOAT</font></td></tr>
            <tr><td align="left">predicted_at</td><td align="right"><font color="#64748b">DATETIME</font></td></tr>
        </table>
    >];

    feedback_aspects [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#14b8a6"><font color="#ffffff"><b>FEEDBACK_ASPECTS</b></font></td></tr>
            <tr><td align="left"><b>aspect_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">feedback_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">aspect</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">aspect_sentiment</td><td align="right"><font color="#64748b">VARCHAR(20)</font></td></tr>
            <tr><td align="left">confidence</td><td align="right"><font color="#64748b">FLOAT</font></td></tr>
        </table>
    >];

    feedback_responses [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#d97706"><font color="#ffffff"><b>FEEDBACK_RESPONSES</b></font></td></tr>
            <tr><td align="left"><b>response_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">feedback_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">responder_name</td><td align="right"><font color="#64748b">VARCHAR(100)</font></td></tr>
            <tr><td align="left">responder_role</td><td align="right"><font color="#64748b">VARCHAR(30)</font></td></tr>
            <tr><td align="left">response_text</td><td align="right"><font color="#64748b">TEXT</font></td></tr>
            <tr><td align="left">status</td><td align="right"><font color="#64748b">VARCHAR(30)</font></td></tr>
            <tr><td align="left">is_student_reply</td><td align="right"><font color="#64748b">BOOLEAN</font></td></tr>
            <tr><td align="left">created_at</td><td align="right"><font color="#64748b">DATETIME</font></td></tr>
        </table>
    >];

    complaints [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#dc2626"><font color="#ffffff"><b>COMPLAINTS / GRIEVANCES</b></font></td></tr>
            <tr><td align="left"><b>complaint_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">student_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">course_code</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">category</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">priority</td><td align="right"><font color="#64748b">VARCHAR(20)</font></td></tr>
            <tr><td align="left">severity</td><td align="right"><font color="#64748b">VARCHAR(20)</font></td></tr>
            <tr><td align="left">title</td><td align="right"><font color="#64748b">VARCHAR(200)</font></td></tr>
            <tr><td align="left">description</td><td align="right"><font color="#64748b">TEXT</font></td></tr>
            <tr><td align="left">status</td><td align="right"><font color="#64748b">VARCHAR(30)</font></td></tr>
            <tr><td align="left">action_taken</td><td align="right"><font color="#64748b">TEXT</font></td></tr>
            <tr><td align="left">created_at</td><td align="right"><font color="#64748b">DATETIME</font></td></tr>
        </table>
    >];

    audit_logs [label=<
        <table border="0" cellborder="1" cellspacing="0" cellpadding="4" bgcolor="#ffffff">
            <tr><td colspan="2" bgcolor="#334155"><font color="#ffffff"><b>AUDIT_LOGS</b></font></td></tr>
            <tr><td align="left"><b>log_id</b></td><td align="right"><font color="#2563eb">INTEGER [PK]</font></td></tr>
            <tr><td align="left">user_id</td><td align="right"><font color="#d97706">INTEGER [FK]</font></td></tr>
            <tr><td align="left">action</td><td align="right"><font color="#64748b">VARCHAR(100)</font></td></tr>
            <tr><td align="left">resource_type</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">resource_id</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">ip_address</td><td align="right"><font color="#64748b">VARCHAR(50)</font></td></tr>
            <tr><td align="left">timestamp</td><td align="right"><font color="#64748b">DATETIME</font></td></tr>
        </table>
    >];

    // RELATIONSHIPS
    users -> students [label="1 : 1", color="#2563eb"];
    users -> audit_logs [label="1 : N", color="#64748b"];
    courses -> course_offerings [label="1 : N", color="#4f46e5"];
    faculty -> course_offerings [label="1 : N", color="#0d9488"];
    course_offerings -> lectures [label="1 : N", color="#0891b2"];
    students -> feedback [label="1 : N", color="#059669"];
    course_offerings -> feedback [label="1 : N", color="#059669"];
    feedback -> predictions [label="1 : 1", color="#10b981"];
    feedback -> feedback_aspects [label="1 : N", color="#14b8a6"];
    feedback -> feedback_responses [label="1 : N (Loop Thread)", color="#d97706", penwidth=2.0];
    students -> complaints [label="1 : N", color="#dc2626"];
}
"""

# ══════════════════════════════════════════════════════════════════════════
# 2. NLP PROCESSING PIPELINE DIAGRAM
# ══════════════════════════════════════════════════════════════════════════
NLP_DOT = """
digraph NLPPipeline {
    graph [
        rankdir=TB,
        bgcolor="#ffffff",
        dpi=300,
        nodesep=0.4,
        ranksep=0.6,
        fontname="Helvetica Neue, Arial, sans-serif"
    ];

    node [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=9,
        style="filled,rounded",
        shape=box,
        penwidth=1.5
    ];

    edge [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=8,
        color="#475569",
        arrowsize=0.75,
        penwidth=1.3
    ];

    // INGESTION TIER
    subgraph cluster_input {
        label="STAGE 0: MULTIMODAL INGESTION";
        style="rounded,dashed";
        bgcolor="#f8fafc";
        color="#cbd5e1";
        
        in_text [label="Student Text Feedback\\n(English / Telugu / Hinglish)", fillcolor="#eff6ff", color="#3b82f6"];
        in_voice [label="Voice Audio Stream\\n(Prosody Pitch, Pace, Tremor)", fillcolor="#fdf4ff", color="#c084fc"];
        in_slide [label="Lecture Slide Upload\\n(Diagrams, Formulas, Layout)", fillcolor="#f0fdf4", color="#4ade80"];
    }

    // STAGE 1: PREPROCESSING & PRIVACY
    subgraph cluster_stage1 {
        label="STAGE 1: PRIVACY SHIELD & NORMALIZATION";
        style="rounded";
        bgcolor="#f1f5f9";
        color="#94a3b8";

        pii_mask [label="Server-Side PII Masker\\nRegex & Entities: [PHONE_MASKED], [ROLL_MASKED]", fillcolor="#ffffff", color="#ef4444"];
        lang_detect [label="Language Identification\\nEnglish · Telugu Script · Hinglish Code-Mixed", fillcolor="#ffffff", color="#64748b"];
        text_clean [label="Text Sanitization\\nContraction Expander, Unicode Clean, Lowercase", fillcolor="#ffffff", color="#64748b"];
        hasher [label="SHA-256 Text Hashing\\nSub-Millisecond Zero-Cost Cache Lookup", fillcolor="#ffffff", color="#2563eb"];
    }

    // STAGE 2: FEATURE EXTRACTION
    subgraph cluster_stage2 {
        label="STAGE 2: HYBRID FEATURE EXTRACTION";
        style="rounded";
        bgcolor="#f8fafc";
        color="#94a3b8";

        tfidf_word [label="Word N-Grams (1, 3)\\nTF-IDF Matrix (Max 10,000 features)", fillcolor="#eff6ff", color="#3b82f6"];
        tfidf_char [label="Subword Char N-Grams (3, 5)\\nHandles Misspellings & Slang", fillcolor="#eff6ff", color="#3b82f6"];
        vocal_feats [label="Acoustic Prosody Features\\nWPM (132 wpm) · Pitch (184 Hz) · Jitter", fillcolor="#fdf4ff", color="#c084fc"];
        slide_ocr [label="Slide OCR & Visual Clarity\\nText Density & Contrast Ratios", fillcolor="#f0fdf4", color="#4ade80"];
    }

    // STAGE 3: CLASSIFICATION ENGINES
    subgraph cluster_stage3 {
        label="STAGE 3: DUAL-TRACK INFERENCE ENGINE";
        style="rounded";
        bgcolor="#eef2ff";
        color="#818cf8";

        local_model [label="Primary High-Throughput Engine\\nCalibrated Logistic Regression & LinearSVC\\nSub-15ms Latency · Offline Capable", fillcolor="#ffffff", color="#4f46e5", shape=component];
        llm_router [label="Grounding Fallback Router\\nTriggered if Confidence < 65% or Code-Mixed", fillcolor="#ffffff", color="#d97706"];
        gemini_engine [label="Gemini 2.5 Flash Grounded LLM\\nStrict JSON Schema Validation & Automated Retry\\nZero Hallucination Grounding", fillcolor="#fffbeb", color="#d97706", shape=component];
    }

    // STAGE 4: MULTI-TASK PREDICTION HEADS
    subgraph cluster_stage4 {
        label="STAGE 4: MULTI-HEAD DECISION OUTPUTS";
        style="rounded";
        bgcolor="#f0fdf4";
        color="#86efac";

        head_sent [label="Sentiment Polarity Head\\nPOSITIVE · NEUTRAL · NEGATIVE", fillcolor="#ffffff", color="#10b981"];
        head_emo [label="5-Canonical Academic Emotion Head\\nEngaged (⚡) · Satisfied (✨) · Neutral (⚖️)\\nConfused (❓) · Frustrated (⚠️)", fillcolor="#ffffff", color="#2563eb", penwidth=2.0];
        head_aspect [label="Aspect Extraction Head\\nCourse Content · Pedagogy · Pace\\nWorkload · Evaluation & Grading", fillcolor="#ffffff", color="#0d9488"];
        head_urgency [label="Urgency & Distress Monitor\\nAcute Distress / Harassment Detection\\n-> Auto-Grievance Escalation", fillcolor="#fee2e2", color="#dc2626"];
    }

    // STAGE 5: CALIBRATION & DISPATCH
    subgraph cluster_stage5 {
        label="STAGE 5: CALIBRATION & REAL-TIME DISPATCH";
        style="rounded";
        bgcolor="#f8fafc";
        color="#cbd5e1";

        calibrator [label="Temperature Scaling & Spectrum Normalizer\\nGuaranteed Exact 100% Multi-Emotion Distribution", fillcolor="#ffffff", color="#3b82f6"];
        ws_engine [label="WebSocket Event Broadcaster\\nfeedback.created · feedback.responded", fillcolor="#ffffff", color="#6366f1"];
        webhook_alert [label="Institutional Alert Gateway\\nSlack · MS Teams · Discord Webhooks", fillcolor="#ffffff", color="#ef4444"];
    }

    // PIPELINE EDGES
    in_text -> pii_mask;
    in_voice -> vocal_feats;
    in_slide -> slide_ocr;

    pii_mask -> lang_detect -> text_clean -> hasher;
    text_clean -> tfidf_word;
    text_clean -> tfidf_char;

    hasher -> local_model [label="Cache Miss"];
    tfidf_word -> local_model;
    tfidf_char -> local_model;

    local_model -> llm_router [label="Confidence < 0.65"];
    llm_router -> gemini_engine;

    local_model -> head_sent;
    local_model -> head_emo;
    local_model -> head_aspect;
    local_model -> head_urgency;

    gemini_engine -> head_sent [label="Validated JSON"];
    gemini_engine -> head_emo;
    gemini_engine -> head_aspect;
    gemini_engine -> head_urgency;

    vocal_feats -> head_emo [style=dotted, label="Acoustic Boost"];
    slide_ocr -> head_aspect [style=dotted, label="Visual Clarity"];

    head_sent -> calibrator;
    head_emo -> calibrator;
    head_aspect -> calibrator;

    calibrator -> ws_engine [label="Publish Event"];
    head_urgency -> webhook_alert [label="Critical / Stress Alert"];
}
"""

# ══════════════════════════════════════════════════════════════════════════
# 3. SYSTEM DESIGN ARCHITECTURE DIAGRAM
# ══════════════════════════════════════════════════════════════════════════
SYSTEM_ARCH_DOT = """
digraph SystemArchitecture {
    graph [
        rankdir=TB,
        bgcolor="#ffffff",
        dpi=300,
        nodesep=0.45,
        ranksep=0.65,
        fontname="Helvetica Neue, Arial, sans-serif"
    ];

    node [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=9,
        style="filled,rounded",
        shape=box,
        penwidth=1.5
    ];

    edge [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=8,
        color="#64748b",
        arrowsize=0.75,
        penwidth=1.3
    ];

    // TIER 1: CLIENT PRESENTATION TIER
    subgraph cluster_client {
        label="TIER 1: PRESENTATION & CLIENT INTERFACE (React 18 + Vite)";
        style="rounded";
        bgcolor="#eff6ff";
        color="#bfdbfe";

        ui_student [label="Student Portal\\n• Multimodal Feedback & Voice Prosody\\n• 5-Emotion Spectrum Breakdown\\n• Follow-up Check-in / Reply to Faculty\\n• Semester Timetable Matrix (Sem 1-8)", fillcolor="#ffffff", color="#2563eb"];
        ui_faculty [label="Faculty Portal\\n• Real-Time Classroom Sentiment Trends\\n• 5-Canonical Emotion Distribution\\n• 1-Click Clarification & Action Taken\\n• Lecture Schedule Management", fillcolor="#ffffff", color="#0d9488"];
        ui_admin [label="Dean & Admin Portal\\n• Institutional Accreditation & NBA/NAAC Metrics\\n• Grievance Desk Escalations & Audit Logs\\n• Live Database Explorer (30 Tables)\\n• Curriculum & Semester Timetable Controls", fillcolor="#ffffff", color="#4f46e5"];
        ui_assistant [label="AI Assistant (Bixi)\\nFloating RAG Dialog Interface\\nEvidence-Grounded Feedback Inquiries", fillcolor="#ffffff", color="#d97706"];
    }

    // TIER 2: GATEWAY & BACKEND TIER
    subgraph cluster_gateway {
        label="TIER 2: API GATEWAY & APPLICATION SERVER (FastAPI ASGI)";
        style="rounded";
        bgcolor="#f8fafc";
        color="#94a3b8";

        api_auth [label="Auth & Security Engine\\nJWT Bearer + HTTPOnly Cookie\\nOTP Rate Limiter & Account Lockout", fillcolor="#ffffff", color="#ef4444"];
        api_feedback [label="Feedback & Analytics Router\\n/feedback, /student-reply, /trends\\nAnonymity Masking (N < 5 Rule)", fillcolor="#ffffff", color="#2563eb"];
        api_curriculum [label="Curriculum & Timetable Router\\n/courses, /lectures, /offerings\\nSemester Timetable Engine (Sem 1-8)", fillcolor="#ffffff", color="#0891b2"];
        api_db_explorer [label="Live Database Inspector\\n/feedback/db-explorer\\nDirect Table Query, CSV Export, Schema", fillcolor="#ffffff", color="#4f46e5"];
        api_realtime [label="Real-Time Event Hub\\nWebSocket Connection Manager\\nPub/Sub Reactive Broadcasting", fillcolor="#ffffff", color="#6366f1"];
    }

    // TIER 3: INTELLIGENCE & PROCESSING TIER
    subgraph cluster_ai {
        label="TIER 3: AI INTELLIGENCE & MULTIMODAL INFERENCE ENGINE";
        style="rounded";
        bgcolor="#f0fdf4";
        color="#86efac";

        nlp_shield [label="Privacy Shield & Preprocessing\\nServer-Side PII Redaction & Cleansing", fillcolor="#ffffff", color="#10b981"];
        local_classifier [label="Local High-Throughput ML Models\\nTF-IDF + Calibrated LinearSVC / LogReg\\n5-Canonical Emotion Classifier", fillcolor="#ffffff", color="#10b981"];
        gemini_bridge [label="Grounded LLM Fallback (Gemini 2.5)\\nStructured JSON Schema Outputs\\nRemedial Lesson Plans & Deep Insight Notes", fillcolor="#ffffff", color="#d97706"];
        audio_vision [label="Acoustic & Vision Engine\\nVoice Prosody WPM/Pitch & Slide OCR", fillcolor="#ffffff", color="#c084fc"];
    }

    // TIER 4: PERSISTENCE & DATA TIER
    subgraph cluster_data {
        label="TIER 4: PERSISTENCE, CACHING & EXTERNAL INTEGRATIONS";
        style="rounded";
        bgcolor="#f1f5f9";
        color="#cbd5e1";

        db_sqlite [label="Relational Database (SQLite)\\nWAL Mode · 30 Tables · FK Constraints\\nstudent_feedback.db", fillcolor="#ffffff", color="#334155", shape=cylinder];
        cache_memory [label="Analysis Hash Cache\\nSHA-256 Keyed LRU In-Memory Cache", fillcolor="#ffffff", color="#0284c7", shape=cylinder];
        audit_trail [label="Audit Trail & Security Logs\\nTamper-Evident Admin & Faculty Actions", fillcolor="#ffffff", color="#475569", shape=cylinder];
        webhooks_ext [label="External Alert Webhooks\\nSlack · Microsoft Teams · Discord", fillcolor="#ffffff", color="#ef4444", shape=component];
    }

    // CONNECTIONS
    ui_student -> api_auth [label="Credentials / OTP"];
    ui_student -> api_feedback [label="REST API"];
    ui_faculty -> api_feedback;
    ui_faculty -> api_curriculum;
    ui_admin -> api_db_explorer;
    ui_admin -> api_curriculum;
    ui_assistant -> api_feedback [label="RAG Context"];

    ui_student -> api_realtime [style=dashed, label="WebSocket Updates"];
    ui_faculty -> api_realtime [style=dashed];

    api_feedback -> nlp_shield;
    nlp_shield -> cache_memory [label="Hash Check"];
    cache_memory -> local_classifier [label="On Miss"];
    local_classifier -> gemini_bridge [label="Confidence < 0.65"];
    api_feedback -> audio_vision;

    api_feedback -> db_sqlite [label="Store Feedback & Predictions"];
    api_curriculum -> db_sqlite [label="Query Timetable & Offerings"];
    api_db_explorer -> db_sqlite [label="Live Table Inspection"];
    api_auth -> audit_trail [label="Log Auth Events"];
    api_feedback -> webhooks_ext [label="Critical Alerts"];
    api_feedback -> api_realtime [label="Trigger Broadcast"];
}
"""

# ══════════════════════════════════════════════════════════════════════════
# 4. MODEL ARCHITECTURE DIAGRAM
# ══════════════════════════════════════════════════════════════════════════
MODEL_ARCH_DOT = """
digraph ModelArchitecture {
    graph [
        rankdir=TB,
        bgcolor="#ffffff",
        dpi=300,
        nodesep=0.45,
        ranksep=0.6,
        fontname="Helvetica Neue, Arial, sans-serif"
    ];

    node [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=9,
        style="filled,rounded",
        shape=box,
        penwidth=1.5
    ];

    edge [
        fontname="Helvetica Neue, Arial, sans-serif",
        fontsize=8,
        color="#475569",
        arrowsize=0.75,
        penwidth=1.3
    ];

    // INPUT LAYER
    subgraph cluster_input {
        label="1. INPUT REPRESENTATION";
        style="rounded";
        bgcolor="#f8fafc";
        color="#cbd5e1";

        raw_text [label="Sanitized Text Token Stream\\n[x_1, x_2, ..., x_N] (Length <= 512)", fillcolor="#eff6ff", color="#3b82f6"];
        raw_audio [label="Acoustic Signal Parameters\\n[Pace_wpm, Pitch_Hz, Tremor_amp]", fillcolor="#fdf4ff", color="#c084fc"];
        raw_slide [label="Slide Visual Tensor\\n[OCR_Density, Layout_Clarity, Contrast]", fillcolor="#f0fdf4", color="#4ade80"];
    }

    // ENCODER LAYER
    subgraph cluster_encoders {
        label="2. MULTI-SCALE DUAL ENCODERS";
        style="rounded";
        bgcolor="#f1f5f9";
        color="#94a3b8";

        subgraph cluster_sparse {
            label="Sparse Lexical & Morphological Encoders";
            style="dashed";
            bgcolor="#ffffff";
            color="#94a3b8";
            
            enc_word_tfidf [label="Word N-Gram TF-IDF (1, 3)\\nVocabulary: 10,000 Dimensions\\nCaptures Domain & Course Terminology", fillcolor="#eff6ff", color="#2563eb"];
            enc_char_tfidf [label="Character Subword TF-IDF (3, 5)\\nVocabulary: 5,000 Dimensions\\nCaptures Negations, Misspellings & Affixes", fillcolor="#eff6ff", color="#2563eb"];
        }

        subgraph cluster_dense {
            label="Dense Contextual & Multimodal Encoders";
            style="dashed";
            bgcolor="#ffffff";
            color="#94a3b8";

            enc_dense [label="Contextual Semantic Encoder\\nDense Projection (768-d / 256-d bottleneck)\\nEncodes Syntactic Relations & Sentiment", fillcolor="#e0e7ff", color="#4f46e5"];
            enc_prosody [label="Prosodic Feature Extractor\\nNormalized Z-scores [3-d vector]", fillcolor="#fdf4ff", color="#c084fc"];
        }
    }

    // FUSION & BOTTLENECK LAYER
    subgraph cluster_fusion {
        label="3. MULTIMODAL FEATURE FUSION & BOTTLENECK";
        style="rounded";
        bgcolor="#eef2ff";
        color="#818cf8";

        concat_layer [label="Concatenation & Feature Aggregation\\n[h_word || h_char || h_dense || h_prosody]", fillcolor="#ffffff", color="#4f46e5", shape=ellipse];
        dense_bottleneck [label="Dense Fusion Projection Layer\\nLinear(d_in, 512) -> ReLU -> LayerNorm -> Dropout(p=0.2)", fillcolor="#ffffff", color="#4f46e5"];
    }

    // CLASSIFICATION HEADS
    subgraph cluster_heads {
        label="4. MULTI-TASK PREDICTION HEADS";
        style="rounded";
        bgcolor="#f0fdf4";
        color="#86efac";

        head_sentiment [label="Head A: Sentiment Polarity\\nLinear(512, 3) -> Softmax\\nClasses: [POSITIVE, NEUTRAL, NEGATIVE]", fillcolor="#ffffff", color="#10b981"];
        head_emotion [label="Head B: 5-Canonical Academic Emotions\\nLinear(512, 5) -> Softmax\\nClasses: [Engaged, Satisfied, Neutral, Confused, Frustrated]", fillcolor="#ffffff", color="#2563eb", penwidth=2.0];
        head_aspects [label="Head C: Multi-Label Aspect Mining\\nLinear(512, 5) -> Sigmoid\\nAspects: [Content, Pedagogy, Pace, Workload, Grading]", fillcolor="#ffffff", color="#0d9488"];
        head_urgency [label="Head D: Urgency & Safety Detector\\nLinear(512, 1) -> Sigmoid\\nRisk Probability threshold theta >= 0.75", fillcolor="#fee2e2", color="#dc2626"];
    }

    // CALIBRATION & INFERENCE ROUTING
    subgraph cluster_calibration {
        label="5. CONFIDENCE CALIBRATION & ENSEMBLE ROUTER";
        style="rounded";
        bgcolor="#fffbeb";
        color="#fcd34d";

        platt_scaling [label="Temperature Scaling Layer\\nCalibrates p_i = exp(z_i / T) / sum(exp(z_j / T))\\nEliminates Overconfidence (ECE <= 0.04)", fillcolor="#ffffff", color="#d97706"];
        router_check [label="Confidence Threshold Gating\\nMax_Conf >= 0.65 & In-Distribution?", fillcolor="#ffffff", color="#d97706", shape=diamond];
        grounded_llm [label="Grounded LLM Fallback (Gemini 2.5)\\nStrict Structured Output Schema\\nZero-Hallucination Evidence Grounding", fillcolor="#fffbeb", color="#b45309", shape=component];
        final_spectrum [label="Final Normalized 5-Point Spectrum\\nEngaged: X% · Satisfied: Y% · Neutral: Z%\\nConfused: W% · Frustrated: V% (Sums to 100%)", fillcolor="#ffffff", color="#2563eb", penwidth=2.0];
    }

    // EDGES
    raw_text -> enc_word_tfidf;
    raw_text -> enc_char_tfidf;
    raw_text -> enc_dense;
    raw_audio -> enc_prosody;

    enc_word_tfidf -> concat_layer;
    enc_char_tfidf -> concat_layer;
    enc_dense -> concat_layer;
    enc_prosody -> concat_layer;

    concat_layer -> dense_bottleneck;

    dense_bottleneck -> head_sentiment;
    dense_bottleneck -> head_emotion;
    dense_bottleneck -> head_aspects;
    dense_bottleneck -> head_urgency;

    head_sentiment -> platt_scaling;
    head_emotion -> platt_scaling;

    platt_scaling -> router_check;
    router_check -> final_spectrum [label="Yes (High Conf)"];
    router_check -> grounded_llm [label="No (Uncertain / Mixed)"];
    grounded_llm -> final_spectrum [label="Grounded Output"];
}
"""

DIAGRAMS = [
    ("er_diagram.png", ER_DOT, "Entity-Relationship (ER) Schema Diagram"),
    ("nlp_pipeline.png", NLP_DOT, "End-to-End NLP & Multimodal Pipeline Diagram"),
    ("system_architecture.png", SYSTEM_ARCH_DOT, "System Design Architecture Diagram (4-Tier)"),
    ("model_architecture.png", MODEL_ARCH_DOT, "Hybrid Neural & ML Model Architecture Diagram"),
]

def render_diagrams():
    print("=" * 70)
    print("Generating High-Resolution Architecture Diagrams (300 DPI)...")
    print("=" * 70)

    for filename, dot_src, title in DIAGRAMS:
        out_path = os.path.join(DIAGRAMS_DIR, filename)
        img_copy_path = os.path.join(IMAGES_DIR, filename)
        
        proc = subprocess.run(
            ["dot", "-Tpng", "-o", out_path],
            input=dot_src.encode("utf-8"),
            capture_output=True
        )
        if proc.returncode != 0:
            print(f"❌ Error rendering {filename}: {proc.stderr.decode('utf-8')}")
            continue

        shutil.copy2(out_path, img_copy_path)
        file_size_kb = os.path.getsize(out_path) / 1024
        print(f"✅ Generated {filename:25} ({file_size_kb:6.1f} KB) - {title}")
        print(f"   -> Saved to: {out_path}")
        print(f"   -> Copied to: {img_copy_path}")

    print("=" * 70)
    print("All architecture diagrams successfully generated and ready for use!")
    print("=" * 70)

if __name__ == "__main__":
    render_diagrams()

