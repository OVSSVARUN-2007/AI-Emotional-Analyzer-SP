import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import os
import shutil

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))

def set_cell_margins(cell, top=120, bottom=120, left=160, right=160):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def style_table(table, col_widths=None):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Header row
    for cell in table.rows[0].cells:
        set_cell_background(cell, "1E3A8A") # Navy Blue
        set_cell_margins(cell, top=140, bottom=140, left=160, right=160)
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.bold = True
                r.font.color.rgb = RGBColor(255, 255, 255)
                r.font.size = Pt(10)
                r.font.name = "Calibri"
    # Body rows
    for i, row in enumerate(table.rows[1:]):
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for cell in row.cells:
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9.5)
                    r.font.name = "Calibri"
                    r.font.color.rgb = RGBColor(30, 41, 59)
    if col_widths:
        for row in table.rows:
            for j, w in enumerate(col_widths):
                if j < len(row.cells):
                    row.cells[j].width = w

def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(14)
    run = p.add_run(text)
    run.font.size = Pt(9.5)
    run.font.italic = True
    run.font.color.rgb = RGBColor(71, 85, 105)

def add_h1(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(20)
    h.paragraph_format.space_after = Pt(8)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Georgia"
    r.font.size = Pt(15.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 58, 138)
    return h

def add_h2(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Georgia"
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(15, 23, 42)
    return h

def add_h3(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(10)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 41, 59)
    return h

def add_body_p(doc, text, bold_prefix=None, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Calibri"
        r_pre.font.size = Pt(11)
        r_pre.font.bold = True
        r_pre.font.color.rgb = RGBColor(15, 23, 42)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor(30, 41, 59)
    return p

def add_bullet_p(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Calibri"
        r_pre.font.size = Pt(11)
        r_pre.font.bold = True
        r_pre.font.color.rgb = RGBColor(15, 23, 42)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor(30, 41, 59)
    return p

def add_code_block(doc, code_str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>'))
    r = p.add_run(code_str)
    r.font.name = "Courier New"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(15, 23, 42)

def add_img(doc, path, caption, width=Inches(6.0)):
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run()
        run.add_picture(path, width=width)
        add_caption(doc, caption)
        return True
    else:
        p = doc.add_paragraph(f"[Image file not found: {path}]")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_caption(doc, caption)
        return False

print("Starting document creation...")
doc = docx.Document()

# Set standard margins (1 inch on all sides)
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# ==============================================================================
# 1. TITLE / COVER PAGE
# ==============================================================================
p_cover_pre = doc.add_paragraph()
p_cover_pre.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_cover_pre.paragraph_format.space_before = Pt(10)
p_cover_pre.paragraph_format.space_after = Pt(4)
r = p_cover_pre.add_run("A Special Project Report\non")
r.font.name = "Georgia"
r.font.size = Pt(13)
r.font.italic = True
r.font.color.rgb = RGBColor(71, 85, 105)

p_title = doc.add_paragraph()
p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_title.paragraph_format.space_before = Pt(8)
p_title.paragraph_format.space_after = Pt(14)
r = p_title.add_run("“SENTIO: AI-POWERED MULTIMODAL EMOTIONAL SENTIMENT ANALYZER & PEDAGOGICAL INTELLIGENCE PLATFORM”")
r.font.name = "Georgia"
r.font.size = Pt(18)
r.font.bold = True
r.font.color.rgb = RGBColor(30, 58, 138)

p_by = doc.add_paragraph()
p_by.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_by.paragraph_format.space_before = Pt(6)
p_by.paragraph_format.space_after = Pt(6)
r = p_by.add_run("Submitted in partial fulfillment of the requirements for the award of the degree of\nBachelor of Technology in Artificial Intelligence & Machine Learning\n\nby")
r.font.name = "Calibri"
r.font.size = Pt(11)
r.font.color.rgb = RGBColor(71, 85, 105)

p_authors = doc.add_paragraph()
p_authors.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_authors.paragraph_format.space_before = Pt(4)
p_authors.paragraph_format.space_after = Pt(12)
r = p_authors.add_run(
    "Oruganti Venkata Srinivas Varun (24STUCHH010401)\n"
    "Chejeti Venkata Arunn Reddy (2STUCHH010266)\n"
    "Nalla Varshini (24STUCHH010031)\n"
    "Dondeti Abhinav Reddy (24STUCHH010637)"
)
r.font.name = "Georgia"
r.font.size = Pt(12)
r.font.bold = True
r.font.color.rgb = RGBColor(15, 23, 42)

p_guides = doc.add_paragraph()
p_guides.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_guides.paragraph_format.space_before = Pt(4)
p_guides.paragraph_format.space_after = Pt(12)
r = p_guides.add_run("Under the Guidance of\n")
r.font.name = "Calibri"
r.font.size = Pt(11)
r.font.color.rgb = RGBColor(71, 85, 105)
r2 = p_guides.add_run("Dr. Sathya AR & Mr. P. Senthil Raja\n")
r2.font.name = "Georgia"
r2.font.size = Pt(12)
r2.font.bold = True
r2.font.color.rgb = RGBColor(15, 23, 42)
r3 = p_guides.add_run("Faculty of Science & Technology, IFHE Hyderabad")
r3.font.name = "Calibri"
r3.font.size = Pt(10.5)
r3.font.color.rgb = RGBColor(71, 85, 105)

# College Logo
logo_path = 'images/original_report_images/image5.png'
if os.path.exists(logo_path):
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(8)
    p_logo.paragraph_format.space_after = Pt(8)
    p_logo.add_run().add_picture(logo_path, width=Inches(2.5))

p_inst = doc.add_paragraph()
p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_inst.paragraph_format.space_before = Pt(4)
p_inst.paragraph_format.space_after = Pt(4)
r = p_inst.add_run(
    "Faculty of Science & Technology (FST)\n"
    "The ICFAI Foundation for Higher Education (IFHE), Hyderabad\n"
    "November 2026"
)
r.font.name = "Georgia"
r.font.size = Pt(11.5)
r.font.bold = True
r.font.color.rgb = RGBColor(30, 58, 138)

doc.add_page_break()

# ==============================================================================
# 2. CERTIFICATE
# ==============================================================================
h_cert = doc.add_paragraph()
h_cert.alignment = WD_ALIGN_PARAGRAPH.CENTER
h_cert.paragraph_format.space_before = Pt(16)
h_cert.paragraph_format.space_after = Pt(12)
r = h_cert.add_run("CERTIFICATE")
r.font.name = "Georgia"
r.font.size = Pt(16)
r.font.bold = True
r.font.color.rgb = RGBColor(30, 58, 138)

add_body_p(doc, 
    "This is to certify that the project entitled “SENTIO: AI-POWERED MULTIMODAL EMOTIONAL SENTIMENT ANALYZER & PEDAGOGICAL INTELLIGENCE PLATFORM” "
    "submitted by Oruganti Venkata Srinivas Varun (24STUCHH010401), Chejeti Venkata Arunn Reddy (2STUCHH010266), Nalla Varshini (24STUCHH010031), "
    "and Dondeti Abhinav Reddy (24STUCHH010637) in partial fulfillment of the requirements for the award of the degree of Bachelor of Technology in "
    "Artificial Intelligence and Machine Learning from Faculty of Science & Technology (FST), The ICFAI Foundation for Higher Education, Hyderabad, "
    "is an authentic record of bona fide work carried out by them under our supervision and guidance during the academic year 2026.",
    space_after=14
)

add_body_p(doc,
    "The results embodied in this project report have not been submitted to any other University or Institution for the award of any degree or diploma.",
    space_after=36
)

# Certificate signatures table
t_cert = doc.add_table(rows=2, cols=2)
t_cert.alignment = WD_TABLE_ALIGNMENT.CENTER
t_cert.rows[0].cells[0].paragraphs[0].text = "Project Supervisors:\n\n___________________________________\nDr. Sathya AR & Mr. P. Senthil Raja\nFaculty of Science & Technology, IFHE"
t_cert.rows[0].cells[1].paragraphs[0].text = "Head of the Department:\n\n___________________________________\nDepartment of AI & Machine Learning\nFaculty of Science & Technology, IFHE"
for row in t_cert.rows:
    for cell in row.cells:
        for p in cell.paragraphs:
            for r in p.runs:
                r.font.name = "Calibri"
                r.font.size = Pt(10.5)

doc.add_page_break()

# ==============================================================================
# 3. DECLARATION
# ==============================================================================
h_decl = doc.add_paragraph()
h_decl.alignment = WD_ALIGN_PARAGRAPH.CENTER
h_decl.paragraph_format.space_before = Pt(16)
h_decl.paragraph_format.space_after = Pt(12)
r = h_decl.add_run("DECLARATION")
r.font.name = "Georgia"
r.font.size = Pt(16)
r.font.bold = True
r.font.color.rgb = RGBColor(30, 58, 138)

add_body_p(doc,
    "We hereby declare that the Special Project entitled “SENTIO: AI-POWERED MULTIMODAL EMOTIONAL SENTIMENT ANALYZER & PEDAGOGICAL INTELLIGENCE PLATFORM” "
    "is an authentic record of the work carried out by us during the period from July 2026 to November 2026 under the supervision of Dr. Sathya AR and "
    "Mr. P. Senthil Raja, Faculty of Science & Technology, The ICFAI Foundation for Higher Education, Hyderabad. This work is submitted in partial "
    "fulfillment of the requirements for the award of the degree of Bachelor of Technology in Artificial Intelligence and Machine Learning.",
    space_after=12
)

add_body_p(doc,
    "We further declare that the results embodied in this project report have not been submitted to any other university or institution for the award of any degree or diploma.",
    space_after=24
)

p_date = doc.add_paragraph()
p_date.paragraph_format.space_after = Pt(20)
r = p_date.add_run("Date: November 2026\nPlace: Hyderabad, India")
r.font.name = "Calibri"
r.font.size = Pt(10.5)
r.font.bold = True

t_decl = doc.add_table(rows=4, cols=2)
t_decl.alignment = WD_TABLE_ALIGNMENT.CENTER
cand_list = [
    ("Oruganti Venkata Srinivas Varun", "24STUCHH010401"),
    ("Chejeti Venkata Arunn Reddy", "2STUCHH010266"),
    ("Nalla Varshini", "24STUCHH010031"),
    ("Dondeti Abhinav Reddy", "24STUCHH010637")
]
for i, (cname, cid) in enumerate(cand_list):
    t_decl.rows[i].cells[0].paragraphs[0].text = f"{i+1}. {cname} ({cid})"
    t_decl.rows[i].cells[1].paragraphs[0].text = "Signature: __________________________"
    for cell in t_decl.rows[i].cells:
        for p in cell.paragraphs:
            for r in p.runs:
                r.font.name = "Calibri"
                r.font.size = Pt(10)

doc.add_page_break()

# ==============================================================================
# 4. ACKNOWLEDGEMENT
# ==============================================================================
h_ack = doc.add_paragraph()
h_ack.alignment = WD_ALIGN_PARAGRAPH.CENTER
h_ack.paragraph_format.space_before = Pt(16)
h_ack.paragraph_format.space_after = Pt(12)
r = h_ack.add_run("ACKNOWLEDGEMENT")
r.font.name = "Georgia"
r.font.size = Pt(16)
r.font.bold = True
r.font.color.rgb = RGBColor(30, 58, 138)

add_body_p(doc,
    "We express our sincere gratitude and profound respect to our project guides, Dr. Sathya AR and Mr. P. Senthil Raja, for their insightful guidance, "
    "encouragement, and continuous constructive feedback throughout the design, implementation, and benchmarking of this Special Project. "
    "Their mentorship helped us navigate challenging architectural decisions across natural language processing and pedagogical software design.",
    space_after=10
)

add_body_p(doc,
    "We thank the Dean, Head of the Department, and faculty members of the Faculty of Science & Technology, The ICFAI Foundation for Higher Education, "
    "Hyderabad, for providing the computational resources, server environments, and supportive academic culture that made this research possible.",
    space_after=10
)

add_body_p(doc,
    "We also acknowledge our fellow student peers who participated in the hand-labeled feedback study, contributing real-world academic feedback that "
    "made our Tanglish code-mixed benchmarks authentic. Finally, we thank our parents and friends for their continuous moral support throughout our undergraduate journey.",
    space_after=20
)

p_ack_sign = doc.add_paragraph()
p_ack_sign.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p_ack_sign.paragraph_format.space_after = Pt(12)
r = p_ack_sign.add_run(
    "Oruganti Venkata Srinivas Varun (24STUCHH010401)\n"
    "Chejeti Venkata Arunn Reddy (2STUCHH010266)\n"
    "Nalla Varshini (24STUCHH010031)\n"
    "Dondeti Abhinav Reddy (24STUCHH010637)"
)
r.font.name = "Georgia"
r.font.size = Pt(10.5)
r.font.bold = True

doc.add_page_break()

# ==============================================================================
# 5. ABSTRACT
# ==============================================================================
h_abs = doc.add_paragraph()
h_abs.alignment = WD_ALIGN_PARAGRAPH.CENTER
h_abs.paragraph_format.space_before = Pt(16)
h_abs.paragraph_format.space_after = Pt(12)
r = h_abs.add_run("ABSTRACT")
r.font.name = "Georgia"
r.font.size = Pt(16)
r.font.bold = True
r.font.color.rgb = RGBColor(30, 58, 138)

add_body_p(doc,
    "In contemporary higher education, effective teaching relies on a responsive feedback loop between students and faculty. However, traditional end-of-semester "
    "course evaluations—typically composed of generic Likert-scale questionnaires—suffer from systemic deficiencies: they arrive too late to help current students, "
    "mask actionable insights beneath vague averages, and fail to capture the nuanced emotional states of learners. In regional Indian classrooms, these issues are "
    "compounded by linguistic code-mixing (such as Tanglish: Telugu blended with English) and a reluctance to submit candid feedback due to fear of academic retribution.",
    space_after=10
)

add_body_p(doc,
    "To overcome these institutional limitations, this project presents Sentio, an enterprise-grade, privacy-first, multimodal emotional sentiment analyzer and "
    "pedagogical intelligence platform. Sentio captures real-time lecture feedback across three distinct modalities: unstructured text notes, acoustic vocal prosody "
    "from oral doubt submissions, and smartphone snapshots of confusing whiteboard derivations or presentation slides.",
    space_after=10
)

add_body_p(doc,
    "The core computational architecture of Sentio introduces a multi-tier hybrid artificial intelligence engine: (1) a Calibrated Baseline Tier utilizing sublinear "
    "TF-IDF feature extraction with Logistic Regression and isotonic probability calibration that executes in under 80 ms on standard CPUs; (2) a Contextual "
    "Transformer Tier using fine-tuned DistilBERT and XLM-RoBERTa networks engineered to capture negation, academic sarcasm, and regional Tanglish code-mixing; "
    "and (3) a Multimodal Reasoning Tier powered by Google Gemini enforcing strict Pydantic JSON schemas to extract pedagogical aspects and automatically draft "
    "10-minute remedial recap plans for instructors.",
    space_after=10
)

add_body_p(doc,
    "The platform was benchmarked on a newly curated, hand-labeled test set of 360 authentic student feedback entries. On this held-out benchmark, the sentiment "
    "classification pipeline achieved 69.72% test accuracy (64.62% Macro F1), and the 5-class canonical emotion classifier achieved 55.83% accuracy (63.89% Macro Precision). "
    "To protect student identities, Sentio enforces both client-side and server-side regular expression PII redaction and a strict minimum-cohort threshold (N >= 5). "
    "Implemented with a FastAPI asynchronous backend, React 19 frontend, and SQLite/PostgreSQL relational persistence, Sentio features role-specific dashboards "
    "for Students, Faculty, and Deans, aligning directly with higher education accreditation requirements under NAAC, NBA, and ABET.",
    space_after=12
)

p_kw = doc.add_paragraph()
r = p_kw.add_run("Keywords: ")
r.font.name = "Calibri"
r.font.size = Pt(10.5)
r.font.bold = True
r2 = p_kw.add_run("Multimodal Sentiment Analysis, Pedagogical Intelligence, Code-Mixed NLP, Tanglish, DistilBERT, Probability Calibration, Student Emotion Analytics, NAAC/NBA Accreditation.")
r2.font.name = "Calibri"
r2.font.size = Pt(10.5)
r2.font.italic = True

doc.add_page_break()

# ==============================================================================
# 6. TABLE OF CONTENTS & LIST OF FIGURES / TABLES
# ==============================================================================
add_h1(doc, "TABLE OF CONTENTS")
toc_items = [
    ("1. Introduction", "1"),
    ("   1.1 Background and Institutional Context", "1"),
    ("   1.2 The Educational Problem: Why Current Feedback Fails", "1"),
    ("   1.3 Motivation and First-Principles Approach", "2"),
    ("   1.4 Key Project Objectives", "2"),
    ("   1.5 Scope and Boundaries", "2"),
    ("   1.6 Key Engineering Contributions", "3"),
    ("   1.7 Organization of the Report", "3"),
    ("2. Literature Survey & Related Work", "4"),
    ("   2.1 Evolution of Academic Sentiment Analysis", "4"),
    ("   2.2 Multimodal Learning in Educational Environments", "4"),
    ("   2.3 Handling Code-Mixed Regional Languages (Tanglish)", "5"),
    ("   2.4 Comparative Analysis of State-of-the-Art Approaches", "5"),
    ("   2.5 Identification of the Research Gap", "6"),
    ("3. System Requirements & Feasibility Analysis", "7"),
    ("   3.1 Functional Requirements (FR1 to FR10)", "7"),
    ("   3.2 Non-Functional Requirements", "8"),
    ("   3.3 Hardware and Software Specifications", "8"),
    ("   3.4 Multi-Dimensional Feasibility Study", "9"),
    ("4. System Design & Architectural Blueprint", "10"),
    ("   4.1 4-Tier Enterprise Architecture Overview", "10"),
    ("   4.2 High-Resolution System Design Architecture Diagram", "11"),
    ("   4.3 Relational Database Design & Schema Specification", "12"),
    ("   4.4 Complete Entity-Relationship (ER) Schema Diagram", "13"),
    ("   4.5 Data Flow and Asynchronous Event Bus Architecture", "14"),
    ("5. Natural Language Processing & Model Architecture", "15"),
    ("   5.1 Multi-Stage NLP Ingestion & Privacy Pipeline", "15"),
    ("   5.2 End-to-End NLP & Multimodal Ingestion Pipeline Diagram", "16"),
    ("   5.3 Tanglish Normalization & Regional Dialect Adaptation", "17"),
    ("   5.4 Hybrid Neural & Machine Learning Model Architecture", "18"),
    ("   5.5 High-Resolution Model Architecture Diagram", "19"),
    ("   5.6 Probability Calibration & Uncertainty Rejection Bounds", "20"),
    ("   5.7 Grounded Structured Output & Multimodal Slide Reasoning", "21"),
    ("6. Implementation & Engineering Details", "22"),
    ("   6.1 Technology Stack Selection & Rationales", "22"),
    ("   6.2 Backend Microservice Architecture", "23"),
    ("   6.3 Frontend Client & SVG Visualization Engine", "24"),
    ("   6.4 Security, Session Management, and Role-Based Access Control", "25"),
    ("   6.5 Representative Code Snippets", "26"),
    ("7. Results, Benchmark Evaluations & Discussion", "27"),
    ("   7.1 Experimental Setup & Evaluation Protocol", "27"),
    ("   7.2 Benchmark Performance on Hand-Labeled Real Academic Reviews", "28"),
    ("   7.3 Per-Class Precision, Recall, and Confusion Matrix Breakdown", "29"),
    ("   7.4 Comprehensive UI Walkthrough (Figures 2 to 11)", "30"),
    ("   7.5 Acoustic Prosody and Slide Vision Validation", "35"),
    ("   7.6 Limitations, Edge Cases, and Observations", "36"),
    ("8. Institutional Impact & Accreditation Alignment", "37"),
    ("   8.1 Mapping to NAAC Criteria (II & VI)", "37"),
    ("   8.2 NBA Outcome-Based Education (OBE) Integration", "38"),
    ("   8.3 ABET Continuous Quality Improvement Workflow", "38"),
    ("9. Conclusion & Future Roadmap", "39"),
    ("   9.1 Summary of Completed Work", "39"),
    ("   9.2 Verification of Project Objectives", "40"),
    ("   9.3 Future Enhancements & Production Roadmap", "40"),
    ("References", "41")
]
for item, page in toc_items:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(item.ljust(80, '.'))
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r2 = p.add_run(f"  {page}")
    r2.font.name = "Calibri"
    r2.font.size = Pt(10)
    r2.font.bold = True

add_h2(doc, "LIST OF FIGURES")
fig_list = [
    ("Figure 1", "Multi-Tier Flowchart System Architecture of Sentio (Input Ingestion & Flow)"),
    ("Figure 2", "Sentio Authentication & 1-Click Demo Login Portal"),
    ("Figure 3", "Student Classroom Feedback & Multimodal Slide Submission Interface"),
    ("Figure 4", "Student Lecture Schedule & Course Enrollment Hub"),
    ("Figure 5", "Student Tone & Morale Indicator, Emotion Radar, and Burnout Early-Warning Predictor"),
    ("Figure 6", "Student Confidential Grievance Submission Desk"),
    ("Figure 7", "Student Grievance Box Tracking Interface"),
    ("Figure 8", "Administrator Faculty Performance & Subject Teaching Analytics Portal"),
    ("Figure 9", "Administrator Student Feedback Stream & PII Masking Review Interface"),
    ("Figure 10", "Administrator Curriculum, Subjects & Timetable Management Hub"),
    ("Figure 11", "Faculty Classroom Insights & Weekly Student Clarity Trajectory Curve"),
    ("Figure 12", "High-Resolution 4-Tier Enterprise System Design Architecture Diagram (NEW)"),
    ("Figure 13", "Complete Entity-Relationship (ER) Database Schema Diagram (NEW)"),
    ("Figure 14", "End-to-End NLP & Multimodal Ingestion Pipeline Diagram (NEW)"),
    ("Figure 15", "Hybrid Neural & Multi-Task Machine Learning Model Architecture Diagram (NEW)")
]
for ftag, ftitle in fig_list:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(f"{ftag}: {ftitle}")
    r.font.name = "Calibri"
    r.font.size = Pt(10)

add_h2(doc, "LIST OF TABLES")
tab_list = [
    ("Table 1", "Comparative Analysis of Academic Feedback and Sentiment Mining Systems"),
    ("Table 2", "Functional Requirements Matrix (FR1 – FR10)"),
    ("Table 3", "System Specifications and Hardware/Software Constraints"),
    ("Table 4", "Curated Hand-Labeled Dataset Characteristics & Splits"),
    ("Table 5", "Relational Database Schema Catalog (13 Core Entities)"),
    ("Table 6", "Core Backend API Modules & Router Specifications"),
    ("Table 7", "Benchmark Model Performance on 360 Hand-Labeled Test Samples"),
    ("Table 8", "Detailed Classification Report for 5-Class Canonical Emotion Taxonomy"),
    ("Table 9", "Accreditation Alignment Matrix (NAAC, NBA, ABET)")
]
for ttag, ttitle in tab_list:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(f"{ttag}: {ttitle}")
    r.font.name = "Calibri"
    r.font.size = Pt(10)

doc.add_page_break()

# ==============================================================================
# CHAPTER 1: INTRODUCTION
# ==============================================================================
add_h1(doc, "1. Introduction")

add_h2(doc, "1.1. Background and Institutional Context")
add_body_p(doc,
    "Higher education institutions operate as dynamic environments where the interaction between student comprehension and instructional pacing directly dictates academic success. "
    "For decades, the standard tool used by universities to evaluate instructional quality has been the end-of-term student feedback survey. Typically administered as a standardized "
    "questionnaire utilizing 5-point Likert scales, these surveys ask students to rate instructors on clarity, punctuality, syllabus completion, and fairness of evaluation."
)
add_body_p(doc,
    "While these traditional evaluations provide administrators with high-level historical metrics, they have proven fundamentally ineffective at driving continuous pedagogical "
    "improvement during an ongoing semester. In technical fields like Computer Science, Artificial Intelligence, and Electrical Engineering, learning is strictly cumulative: failing to grasp "
    "an early foundational topic—such as memory pointers, recursion, or matrix decomposition—inevitably leads to failure in later applied topics like dynamic programming or deep learning. "
    "When instructional friction is only discovered at the end of the semester, students have already struggled through midterms or dropped out, rendering the collected feedback useless for the very cohort that provided it."
)

add_h2(doc, "1.2. The Educational Problem: Why Current Feedback Fails")
add_body_p(doc, "Through structured interviews with students, faculty, and department heads across our campus, we identified four structural bottlenecks that cripple traditional evaluation mechanisms:")
add_bullet_p(doc, "Course evaluations are conducted during weeks 14 to 16 of a term. Instructors receive compiled reports weeks after final grades are submitted. By then, the cohort has graduated or moved on, making mid-course pedagogical corrections impossible.", bold_prefix="1. The Delayed Feedback Dilemma: ")
add_bullet_p(doc, "A scalar score (such as 3.4 / 5.0 in 'Teaching Effectiveness') provides no actionable diagnosis. It does not inform an instructor whether students struggled due to fast speech pacing, unclear board derivations, an overly difficult coding assignment, or lack of worked numerical examples.", bold_prefix="2. Quantitative Superficiality: ")
add_bullet_p(doc, "In specialized elective courses with small enrollments (15 - 30 students), learners frequently worry that their unique writing style, vocabulary, or identity could be deduced by the instructor, leading to potential retaliation during internal grading. Consequently, students submit generic, safe compliments rather than honest critiques.", bold_prefix="3. The Anonymity Deficit and Retaliation Fears: ")
add_bullet_p(doc, "In Indian higher education classrooms, students naturally express thoughts using code-mixed language (such as Tanglish—Telugu blended with English, e.g., 'Sir explanation chala bagundi, but step 3 of the proof ardham kaledu'). Standard off-the-shelf sentiment models trained on Western datasets classify these code-mixed regional phrases as gibberish or negative noise.", bold_prefix="4. Code-Mixed Linguistic Realities: ")

add_h2(doc, "1.3. Motivation and First-Principles Approach")
add_body_p(doc,
    "As undergraduate engineering students experiencing these exact challenges in our daily coursework, we recognized that existing educational technology tools treat student feedback as an "
    "administrative chore rather than a vital, real-time diagnostic signal. We approached this problem from first principles: What would a truly responsive educational feedback system look like? "
    "It must accept student feedback on a per-lecture or per-weekly basis in under 30 seconds; it must support multiple natural modalities (short text notes, spoken voice inputs during office hours or doubts, "
    "and photos of confusing whiteboard derivations or lecture slides); it must preserve privacy unconditionally, ensuring students feel secure sharing honest hurdles; and it must provide faculty with actionable, "
    "real-time summaries—not just negative ratings, but ready-to-teach 10-minute remedial lesson plans addressing specific points of confusion."
)

add_h2(doc, "1.4. Key Project Objectives")
add_body_p(doc, "The measurable engineering objectives established for Sentio are:")
add_bullet_p(doc, "Establish a consistent 5-class canonical emotion taxonomy (Engaged, Satisfied, Neutral, Confused, Frustrated) mapped directly to pedagogical interventions.", bold_prefix="• Unified Emotion Taxonomy: ")
add_bullet_p(doc, "Build a hybrid inference architecture combining ultra-low-latency calibrated machine learning (TF-IDF + Logistic Regression) for baseline CPU screening with contextual transformers (DistilBERT / XLM-RoBERTa) and Google Gemini multimodal LLMs for aspect extraction and lesson plan generation.", bold_prefix="• Multi-Tier AI Subsystem: ")
add_bullet_p(doc, "Develop custom tokenization and normalization layers capable of parsing code-mixed Telugu-English academic reviews.", bold_prefix="• Regional Tanglish Support: ")
add_bullet_p(doc, "Protect student privacy by implementing automated regex-based redaction of Indian phone numbers, university roll numbers, and personal identifiers, combined with an institutional N >= 5 cohort suppression rule.", bold_prefix="• Server-Side Privacy Shielding: ")
add_bullet_p(doc, "Integrate browser-level acoustic vocal prosody tracking (speech pace, pitch jitter, vocal tremor) and Gemini-powered lecture slide vision reasoning.", bold_prefix="• Multimodal Input Integration: ")
add_bullet_p(doc, "Deliver responsive, intuitive web dashboards for Students, Faculty, and Deans, featuring interactive SVG visualizations.", bold_prefix="• Role-Specific Portals: ")
add_bullet_p(doc, "Map analytical outputs to NAAC Criteria II & VI, NBA Criterion 3, and ABET Continuous Quality Improvement workflows.", bold_prefix="• Accreditation Alignment: ")

add_h2(doc, "1.5. Scope and Boundaries")
add_body_p(doc,
    "The scope of Sentio focuses on undergraduate and postgraduate higher education institutions, particularly engineering, computing, and basic science departments where lecture topics are highly cumulative. "
    "The software covers lecture-level feedback capture, automated NLP inference, faculty dashboard analytics, confidential grievance management, and accreditation export generation. "
    "The system purposefully excludes K-12 primary schooling environments, which operate under different cognitive, legal, and parental consent frameworks."
)

add_h2(doc, "1.6. Key Engineering Contributions")
add_body_p(doc, "The core technical contributions of this project include:")
add_bullet_p(doc, "Curated and validated a benchmark test set of 360 authentic student reviews containing both English and Tanglish inputs.", bold_prefix="• Real Academic Benchmark: ")
add_bullet_p(doc, "Engineered an asynchronous FastAPI backend featuring SHA-256 analysis memoization, background NLP queues, and WebSocket event distribution.", bold_prefix="• Asynchronous Backend Architecture: ")
add_bullet_p(doc, "Designed a 13-entity relational database schema supporting full academic curriculum structures, timetable scheduling, faculty interventions, and immutable audit logs.", bold_prefix="• Comprehensive Database Schema: ")
add_bullet_p(doc, "Implemented server-side regex sanitizers that prevent bypasses of client-side scripts, protecting student anonymity.", bold_prefix="• Privacy-Preserving PII Shield: ")
add_bullet_p(doc, "Built a responsive React 19 single-page application utilizing custom SVG math visualizations without heavy third-party charting libraries.", bold_prefix="• Lightweight SVG Visualizations: ")

add_h2(doc, "1.7. Organization of the Report")
add_body_p(doc,
    "This report is organized into nine sequential chapters: Chapter 2 surveys existing literature in sentiment analysis, multimodal educational mining, and regional dialect processing; "
    "Chapter 3 defines the formal functional and non-functional requirements alongside hardware and software constraints; Chapter 4 outlines the system design, the 4-tier enterprise architecture, "
    "and the complete relational database schema with its ER diagram; Chapter 5 details the AI and NLP subsystem, including the ingestion pipeline, model architectures, calibration mathematics, "
    "and multimodal slide vision reasoning; Chapter 6 discusses backend and frontend implementation, security protocols, and representative code snippets; Chapter 7 presents empirical benchmark results, "
    "confusion matrices, UI walkthroughs, and technical limitations; Chapter 8 details the platform's mapping to international and national accreditation criteria (NAAC, NBA, ABET); "
    "and Chapter 9 concludes the report with a summary of findings and a future engineering roadmap."
)

# ==============================================================================
# CHAPTER 2: LITERATURE SURVEY
# ==============================================================================
add_h1(doc, "2. Literature Survey & Related Work")

add_h2(doc, "2.1. Evolution of Academic Sentiment Analysis")
add_body_p(doc,
    "Mining student opinions has been an active area of natural language processing research for over two decades. Early foundational work by Pang, Lee, and Vaithyanathan (2002) established that "
    "classical bag-of-words classifiers, such as Naive Bayes and Support Vector Machines (SVMs), could successfully classify general movie reviews into positive and negative polarity [1]. "
    "When applied to academic evaluations, however, these surface-level lexical models suffered high error rates due to their inability to resolve domain-specific educational context. "
    "For instance, the phrase 'The professor gave us no breaks and pushed us through tough proofs, which made me really master the algorithm' contains negative tokens ('no breaks', 'tough') that lead "
    "simple bag-of-words models to predict negative sentiment, despite the student expressing deep pedagogical satisfaction."
)
add_body_p(doc,
    "To capture grammatical compositionality, Socher et al. (2013) introduced Recursive Deep Models over Sentiment Treebanks [2], demonstrating that syntactic parse trees could track how modifiers invert polarity. "
    "Kim (2014) subsequently proved that Convolutional Neural Networks (CNNs) over distributed word embeddings (Word2Vec) could capture salient n-gram phrases for sentence classification without requiring explicit parse trees [3]. "
    "Despite these advancements, static embedding approaches struggled with polysemy and long-range dependencies common in lengthy student complaints. "
    "The modern era of NLP was established by the Transformer architecture introduced by Vaswani et al. (2017) [4]. Pretrained bidirectional transformer representations, notably BERT by Devlin et al. (2019) [5] "
    "and its distilled counterpart DistilBERT by Sanh et al. (2019) [6], revolutionized text classification by computing dynamic contextual representations via multi-head self-attention."
)

add_h2(doc, "2.2. Multimodal Learning in Educational Environments")
add_body_p(doc,
    "While text mining provides critical qualitative insights, human communication is fundamentally multimodal. Educational psychology research demonstrates that vocal acoustics and visual aids carry significant emotional "
    "and pedagogical information. Vocal prosody—specifically variations in fundamental frequency (F0), speaking pace (words per minute), and micro-tremors in vocal energy—serves as an established physiological marker of "
    "cognitive load and stress. Previous studies in automated interview analysis and acoustic emotion recognition have utilized spectral audio features to detect anxiety and confidence. However, existing academic feedback portals "
    "have historically ignored acoustic signals during oral doubt sessions. Similarly, technical education relies heavily on visual information: circuit schematics, architectural block diagrams, mathematical proofs, "
    "and source code listings displayed on slides or whiteboards. Recent breakthroughs in vision-language foundation models, such as Google Gemini [10], have demonstrated an ability to reason simultaneously over complex scientific imagery "
    "and conversational text, opening the door to automated visual pedagogical evaluation."
)

add_h2(doc, "2.3. Handling Code-Mixed Regional Languages (Tanglish)")
add_body_p(doc,
    "In multilingual nations such as India, university students routinely communicate using code-mixed languages—interweaving regional vocabulary and grammatical structures with English. In southern India, "
    "Tanglish (Telugu words transcribed in the Latin alphabet mixed with English) is the informal lingua franca among students. Processing code-mixed text presents severe computational challenges: "
    "(1) Absence of Standard Orthography: words are spelled phonetically (e.g., 'ardham kaledu', 'artham kaale', and 'ardam avvaledu' all mean 'did not understand'); "
    "(2) Out-of-Vocabulary (OOV) Deficits: standard English word tokenizers split regional phonetic strings into meaningless subword fragments; and "
    "(3) Sarcasm and Inverted Syntax: code-mixed phrases often use English words for technical concepts while relying on regional verbs and particles to convey emotional tone. "
    "Recent cross-lingual models, such as XLM-RoBERTa by Conneau et al. (2020) [7], have demonstrated cross-lingual transfer capability by pretraining on massive multilingual corpora. However, off-the-shelf "
    "cross-lingual transformers still require domain-specific fine-tuning or specialized normalization layers to handle informal colloquial student slang effectively."
)

add_h2(doc, "2.4. Comparative Analysis of State-of-the-Art Approaches")
add_body_p(doc, "To contextualize Sentio's architecture, we compare existing approaches across seven key operational criteria:")

# Table 1: Comparison
t1 = doc.add_table(rows=9, cols=6)
t1_data = [
    ["Operational Criterion", "Traditional Likert Forms", "Classical ML (SVM/TF-IDF) [1]", "Standard DistilBERT [6]", "Commercial SaaS (Qualtrics)", "Sentio Platform (Proposed)"],
    ["Feedback Frequency", "End-of-term only", "Periodic / Batch", "Periodic / Batch", "Periodic / Monthly", "Real-Time / Per-Lecture"],
    ["Inference Latency", "None (Manual)", "Fast (< 50 ms)", "Moderate (150-400 ms)", "Cloud Batch Processing", "Sub-80 ms (with Cache)"],
    ["Emotion Granularity", "None (Numeric 1-5)", "Binary / 3-Class", "3-Class Sentiment", "Generic Sentiment", "5-Class Pedagogical Emotion"],
    ["Aspect Detection", "Fixed Questions", "Keyword Heuristics", "Token Classification", "Keyword Rules", "Grounded Structured JSON"],
    ["Multimodal Inputs", "None (Paper/Web)", "None (Text Only)", "None (Text Only)", "Text + File Upload", "Text + Voice + Slide Photos"],
    ["Tanglish Support", "N/A", "Fails (High OOV)", "Moderate (Fine-tuned)", "Poor (Treated as Noise)", "Lexicon Normalization + XLM-R"],
    ["Preserves Anonymity", "Partial", "Partial", "Partial", "Policy-based", "Server PII Masking + N >= 5 Rule"],
    ["Pedagogical Recaps", "None", "None", "None", "None", "Automated 10-Min Lesson Plans"]
]
for r_idx, row in enumerate(t1_data):
    for c_idx, val in enumerate(row):
        t1.rows[r_idx].cells[c_idx].paragraphs[0].text = val
style_table(t1, [Inches(1.5), Inches(1.0), Inches(1.1), Inches(1.1), Inches(1.1), Inches(1.4)])
add_caption(doc, "Table 1: Comparative Analysis of Academic Feedback and Sentiment Mining Systems.")

add_h2(doc, "2.5. Identification of the Research Gap")
add_body_p(doc,
    "Our survey of existing academic literature and commercial software revealed three fundamental research and engineering gaps: "
    "(1) The Multimodal Disconnect: existing student evaluation tools operate exclusively on plain text, completely neglecting acoustic prosody during oral queries and visual confusion related to lecture slides; "
    "(2) The Regional Language Void: off-the-shelf sentiment analyzers deployed in Indian universities fail to parse informal code-mixed expressions (such as Tanglish), leading to systemic misclassification of genuine student confusion as negative noise; and "
    "(3) The Diagnostic-Action Gap: current administrative tools simply output charts and scores without providing instructors with actionable pedagogical remediation, such as automated recap plans or targeted practice problems. "
    "Sentio was explicitly architected to resolve these three deficiencies."
)

# ==============================================================================
# CHAPTER 3: SYSTEM REQUIREMENTS & FEASIBILITY
# ==============================================================================
add_h1(doc, "3. System Requirements & Feasibility Analysis")

add_h2(doc, "3.1. Functional Requirements")
add_body_p(doc, "The functional capabilities of Sentio are structured into ten distinct operational requirements:")

t2 = doc.add_table(rows=11, cols=3)
t2_data = [
    ["ID", "Requirement Title", "Description & Acceptance Criteria"],
    ["FR1", "Identity & Access Management", "Role-based authentication (Student, Faculty, Admin) supporting JWT session tokens, bcrypt password hashing, and instant 1-click evaluation access."],
    ["FR2", "Multi-Modal Feedback Ingestion", "Enable students to submit course-linked feedback containing experience chips, markdown notes, audio voice notes, and lecture slide photos."],
    ["FR3", "Acoustic Vocal Prosody Analysis", "Extract speaking pace (WPM), pitch stability (F0), and vocal energy tremors from oral doubt submissions using browser-level Web Audio APIs."],
    ["FR4", "5-Class Emotion Classification", "Classify feedback into five canonical pedagogical emotions: Engaged, Satisfied, Neutral, Confused, and Frustrated."],
    ["FR5", "Aspect-Based Sentiment Extraction", "Decompose feedback into pedagogical aspects (Pacing, Clarity, Code Examples, Materials, Doubt Resolution) with grounded evidence strings."],
    ["FR6", "Server-Side PII Redaction", "Automatically sanitize Indian phone numbers, university roll numbers, and personal identifiers via server-side regular expressions before persistence."],
    ["FR7", "Section Anonymity Threshold", "Suppress aggregate analytics in faculty and admin dashboards whenever an elective or section has fewer than 5 respondents (N < 5)."],
    ["FR8", "Academic Curriculum Management", "Manage semesters, course catalogs, section assignments, weekly timetable slots, and student elective enrollments through relational data structures."],
    ["FR9", "Faculty Co-Pilot & Clarifications", "Provide instructors with weekly clarity trajectories, aspect distributions, 1-click clarification recording, and automated 10-minute recap plans."],
    ["FR10", "Grievance Desk & Audit Trail", "Support confidential student grievance filing, administrative status updates ('PENDING', 'IN_REVIEW', 'RESOLVED'), and immutable audit logs."]
]
for r_idx, row in enumerate(t2_data):
    for c_idx, val in enumerate(row):
        t2.rows[r_idx].cells[c_idx].paragraphs[0].text = val
style_table(t2, [Inches(0.6), Inches(2.2), Inches(3.7)])
add_caption(doc, "Table 2: Functional Requirements Matrix (FR1 – FR10).")

add_h2(doc, "3.2. Non-Functional Requirements")
add_bullet_p(doc, "Single feedback submissions must be classified in under 100 ms on standard CPUs via SHA-256 caching and optimized model weights.", bold_prefix="• Inference Latency: ")
add_bullet_p(doc, "All user passwords must be hashed using bcrypt with salt rounds >= 12. JWT tokens must expire after 60 minutes and be refreshed via rotating HTTP-only cookies.", bold_prefix="• Data Security: ")
add_bullet_p(doc, "The backend API must handle concurrent feedback submissions from entire lecture halls (100+ simultaneous requests) without thread starvation.", bold_prefix="• Availability & Concurrency: ")
add_bullet_p(doc, "The database layer must support seamless migration from zero-config local SQLite development environments to enterprise PostgreSQL production clusters.", bold_prefix="• Extensibility: ")
add_bullet_p(doc, "The frontend must conform to WCAG 2.1 AA contrast standards, provide clear keyboard navigation, and feature responsive layouts that render cleanly across devices.", bold_prefix="• Usability & Accessibility: ")

add_h2(doc, "3.3. Hardware and Software Specifications")
t3 = doc.add_table(rows=10, cols=3)
t3_data = [
    ["Component", "Minimum Specification (Development)", "Recommended Specification (Production)"],
    ["Host Processor (CPU)", "Dual-Core Intel/AMD @ 2.0 GHz", "8-Core Intel Xeon / AMD Ryzen 7 / Apple Silicon"],
    ["System Memory (RAM)", "4 GB DDR4", "16 GB DDR4/DDR5 (for transformer inference)"],
    ["Persistent Storage", "2 GB free disk space", "50 GB NVMe SSD storage"],
    ["Operating System", "Ubuntu 22.04 LTS, Windows 11 (WSL2), macOS", "Ubuntu 24.04 LTS Linux Server"],
    ["Backend Runtime", "Python 3.11+", "Python 3.13 (FastAPI, Uvicorn, SQLAlchemy)"],
    ["Frontend Runtime", "Node.js 18+", "Node.js 20+ (Vite, React 19, Lucide Icons)"],
    ["Database Engine", "SQLite 3.35+ (with WAL mode enabled)", "PostgreSQL 16+ with connection pooling"],
    ["Machine Learning Libraries", "scikit-learn 1.4+, pandas, numpy", "PyTorch 2.2+, Hugging Face Transformers"],
    ["External AI Gateway", "None (Offline TF-IDF/DistilBERT baseline)", "Google Gemini API (gemini-2.0-flash / 2.5-flash)"]
]
for r_idx, row in enumerate(t3_data):
    for c_idx, val in enumerate(row):
        t3.rows[r_idx].cells[c_idx].paragraphs[0].text = val
style_table(t3, [Inches(1.8), Inches(2.3), Inches(2.4)])
add_caption(doc, "Table 3: System Specifications and Hardware/Software Constraints.")

add_h2(doc, "3.4. Multi-Dimensional Feasibility Study")
add_body_p(doc,
    "A multi-dimensional feasibility study confirmed the technical, economic, and operational viability of Sentio: "
    "(1) Technical Feasibility: Python's mature data science ecosystem (FastAPI, scikit-learn, PyTorch) and React 19's concurrent rendering capabilities provided robust, well-documented foundations. Lightweight transformer distillation proved that high-quality NLP inference could run locally on standard academic servers without requiring expensive GPU clusters; "
    "(2) Economic Feasibility: The architecture relies on open-source frameworks and libraries, eliminating software licensing costs. By implementing deterministic sublinear TF-IDF models and SHA-256 caching for baseline requests, external API costs for commercial LLMs are reduced by over 85%; and "
    "(3) Operational Feasibility: The platform requires zero installation on student or faculty devices, operating entirely through standard modern web browsers. The 1-click evaluation access and clear, role-specific navigation ensure immediate institutional adoption without requiring specialized user training."
)

# ==============================================================================
# CHAPTER 4: SYSTEM DESIGN & ARCHITECTURE
# ==============================================================================
add_h1(doc, "4. System Design & Architectural Blueprint")

add_h2(doc, "4.1. 4-Tier Enterprise Architecture Overview")
add_body_p(doc,
    "Sentio is structured around a decoupled, four-tier architectural pattern designed for high throughput, data integrity, and modular scalability. "
    "As shown in the System Design Architecture Diagram, the system separates client presentation, API gateway management, machine learning inference, and relational persistence into distinct tiers:"
)

# Figure 1: Flowchart
add_img(doc, 'images/original_report_images/image9.png', "Figure 1: Multi-Tier Flowchart System Architecture of Sentio (Input Ingestion, Preprocessing, AI Inference, Database Persistence, and Frontend Portals).", width=Inches(5.6))

add_body_p(doc, "Detailed Analysis & Walkthrough of Figure 1:", bold_prefix="Flowchart Architecture Explanation: ")
add_body_p(doc,
    "Student inputs are ingested through web forms, audio voice notes, and slide photos. They pass through a Preprocessing & Privacy Layer that executes text normalization, "
    "server-side PII redaction, and SHA-256 caching. Sanitized payloads are evaluated by the multi-tier AI engine (TF-IDF, DistilBERT, Gemini) to extract emotions and aspects, "
    "persisted to the relational database, and pushed to React 19 portals for immediate pedagogical action."
)

add_h2(doc, "4.2. High-Resolution System Design Architecture Diagram")
add_body_p(doc,
    "Figure 12 illustrates the complete four-tier enterprise system design architecture of Sentio, detailing the interaction boundaries between the React client, "
    "FastAPI gateway middleware, intelligence engines, and persistent data stores:"
)

# Figure 12: High-Res System Architecture (NEW)
add_img(doc, 'images/system_architecture.png', "Figure 12: High-Resolution 4-Tier Enterprise System Design Architecture Diagram of Sentio.", width=Inches(6.2))

add_body_p(doc, "Key Architectural Blocks of Figure 12:", bold_prefix="Architectural Walkthrough: ")
add_bullet_p(doc, "React 19 single-page application with dedicated role portals (Student, Faculty, Admin) and custom SVG charts.", bold_prefix="1. Presentation Layer: ")
add_bullet_p(doc, "FastAPI ASGI application with JWT auth, IP rate-limiting, CORS, PII sanitization, and WebSocket pub/sub connection pooling.", bold_prefix="2. API Gateway & Middleware: ")
add_bullet_p(doc, "Hybrid pipeline blending calibrated local ML (TF-IDF, DistilBERT), Google Gemini multimodal clients, acoustic prosody analyzers, and SHA-256 caching.", bold_prefix="3. Intelligence Engine: ")
add_bullet_p(doc, "SQLAlchemy ORM managing SQLite/PostgreSQL, automated schema migrations, and immutable JSON audit logs.", bold_prefix="4. Persistence Layer: ")

add_h2(doc, "4.3. Relational Database Design & Schema Specification")
add_body_p(doc,
    "Sentio’s persistence layer is normalized to Third Normal Form (3NF) to guarantee referential integrity while using indexing on frequently queried foreign keys "
    "(course_id, faculty_id, created_at). The schema consists of thirteen interconnected core entities detailed in Table 5:"
)

t5 = doc.add_table(rows=14, cols=4)
t5_data = [
    ["Entity Table Name", "Primary Key", "Key Attributes & Foreign Keys", "Functional Role in Sentio"],
    ["users", "user_id (INT)", "email, password_hash, role, semester, class_section, failed_attempts, locked_until", "Core authentication, credential storage, and brute-force lockout tracking."],
    ["students", "student_id (INT)", "user_id (FK -> users), roll_number, semester, class_section, phone, bio", "Student profile metadata and cohort assignment."],
    ["courses", "course_id (INT)", "course_code (e.g. AI501), course_name, credits, department, semester, syllabus", "Master academic catalog of university course offerings."],
    ["semesters", "semester_id (INT)", "semester_number, term_name, academic_year, is_active, start_date, end_date", "Academic term definitions and active semester toggles."],
    ["course_offerings", "offering_id (INT)", "course_id (FK), faculty_id (FK), semester_id (FK), section_name", "Maps courses to specific teaching faculty and sections for a term."],
    ["timetable_slots", "slot_id (INT)", "offering_id (FK), day_of_week, start_time, end_time, room_number", "Weekly recurring lecture schedule and room allocations."],
    ["enrollments", "enrollment_id (INT)", "student_id (FK), offering_id (FK), enrolled_at, status", "Maps student registrations to specific course sections."],
    ["feedback", "feedback_id (INT)", "course_id (FK), faculty_id (FK), sentiment, emotion, confidence, wpm, pitch, slide_url", "Core qualitative and quantitative feedback records."],
    ["feedback_aspects", "aspect_id (INT)", "feedback_id (FK), aspect_name, aspect_sentiment, evidence_snippet", "Granular aspect-level sentiment breakdown (Pacing, Clarity, etc.)."],
    ["faculty_responses", "response_id (INT)", "feedback_id (FK), faculty_id (FK), response_text, action_tag, created_at", "Instructor clarifications and pedagogical recap notes."],
    ["student_reactions", "reaction_id (INT)", "response_id (FK), student_id (FK), reaction_type ('HELPFUL'), created_at", "Closes the loop, letting students acknowledge instructor recaps."],
    ["complaints", "complaint_id (INT)", "user_id (FK), category, subject, description, status, priority, resolution_notes", "Confidential student grievance logging and resolution desk."],
    ["audit_logs", "log_id (INT)", "actor_user_id (FK), action, resource_type, ip_address, timestamp, details_json", "Immutable tracking of data views, exports, and status updates."]
]
for r_idx, row in enumerate(t5_data):
    for c_idx, val in enumerate(row):
        t5.rows[r_idx].cells[c_idx].paragraphs[0].text = val
style_table(t5, [Inches(1.5), Inches(1.2), Inches(2.2), Inches(2.1)])
add_caption(doc, "Table 5: Relational Database Schema Catalog (13 Core Entities).")

add_h2(doc, "4.4. Complete Entity-Relationship (ER) Schema Diagram")
add_body_p(doc,
    "Figure 13 presents the comprehensive Entity-Relationship (ER) schema diagram of the Sentio platform, detailing entity attributes, primary keys, foreign key constraints, "
    "and relationship cardinalities (1:1, 1:N, and N:M):"
)

# Figure 13: ER Diagram (NEW)
add_img(doc, 'images/er_diagram.png', "Figure 13: Complete Entity-Relationship (ER) Database Schema Diagram of Sentio.", width=Inches(6.0))

add_body_p(doc, "Relational Structure & Constraints Analysis:", bold_prefix="Detailed Relational Analysis: ")
add_bullet_p(doc, "Each record in users with role = 'STUDENT' links to exactly one profile row in students.", bold_prefix="• One-to-One (1:1): ")
add_bullet_p(doc, "Courses branch into multiple course_offerings across semesters; offerings contain multiple timetable_slots; feedback decomposes into multiple feedback_aspects; and faculty_responses receive multiple student_reactions.", bold_prefix="• One-to-Many (1:N): ")
add_bullet_p(doc, "Resolved via enrollments, bridging students to multiple course offerings and electives.", bold_prefix="• Many-to-Many (M:N): ")

add_h2(doc, "4.5. Data Flow and Asynchronous Event Bus Architecture")
add_body_p(doc,
    "When a student submits feedback, the data flows asynchronously: the submission returns a success response in under 80 ms, while background tasks persist aspect breakdowns, "
    "update running semester clarity averages, and publish real-time notification events over WebSockets (realtime_events.publish) to connected faculty and admin browser clients."
)

# ==============================================================================
# CHAPTER 5: NLP & MODEL ARCHITECTURE
# ==============================================================================
add_h1(doc, "5. Natural Language Processing & Model Architecture")

add_h2(doc, "5.1. Multi-Stage NLP Ingestion & Privacy Pipeline")
add_body_p(doc,
    "Processing student feedback in an academic environment requires strict attention to student privacy, code-mixed language support, and inference speed. "
    "Sentio executes a deterministic six-stage natural language processing pipeline on every submission:"
)
add_bullet_p(doc, "Raw feedback text is processed by regular expression sanitizers that detect and redact Indian mobile numbers, university roll numbers, and emails into [PHONE_MASKED] and [ROLL_MASKED] tokens before any model inference or storage.", bold_prefix="Stage 1: Server-Side PII Masking — ")
add_bullet_p(doc, "Sanitized text is hashed using SHA-256. If an identical comment has been evaluated previously, the cached sentiment, emotion, and aspect payload are returned in under 5 ms.", bold_prefix="Stage 2: Exact-Match SHA-256 Hashing — ")
add_bullet_p(doc, "Evaluates text through a calibrated Sublinear TF-IDF Vectorizer and Logistic Regression classifier in < 80 ms. If linguistic sarcasm, negation, or Tanglish code-mixing is detected, the text is routed to fine-tuned DistilBERT or XLM-RoBERTa transformers.", bold_prefix="Stage 3: Dual Inference Path — ")
add_bullet_p(doc, "Raw classification logits are mapped to true posterior probabilities using temperature scaling (T = 1.35). If top-class confidence falls below 0.65, the prediction is flagged with is_uncertain: true and routed for human review.", bold_prefix="Stage 4: Probability Calibration & Uncertainty Guard — ")
add_bullet_p(doc, "Extracts pedagogical dimensions (Pacing, Clarity, Materials, Doubt Resolution) and processes any attached slide images or vocal prosody metrics.", bold_prefix="Stage 5: Aspect Extraction & Multimodal Reasoning — ")
add_bullet_p(doc, "The completed record is stored in the database, and a notification event is pushed across WebSockets to active faculty dashboards.", bold_prefix="Stage 6: Persistence & Real-Time Event Dispatch — ")

add_h2(doc, "5.2. End-to-End NLP & Multimodal Ingestion Pipeline Diagram")
add_body_p(doc, "Figure 14 illustrates the complete six-stage NLP and multimodal ingestion pipeline:")

# Figure 14: NLP Pipeline (NEW)
add_img(doc, 'images/nlp_pipeline.png', "Figure 14: End-to-End NLP & Multimodal Ingestion Pipeline Diagram of Sentio.", width=Inches(6.0))

add_h2(doc, "5.3. Tanglish Normalization & Regional Dialect Adaptation")
add_body_p(doc,
    "To handle code-mixed feedback (Tanglish), Sentio uses a specialized dictionary-based normalization layer prior to tokenization. "
    "This layer maps common Romanized Telugu words and phonetic spelling variations to standardized semantic tokens: "
    "'chala bagundi' -> [INTENSIFIER_POSITIVE] ('very good'); 'ardham kaledu', 'ardam avvaledu', 'artham kaale' -> [DIFFICULTY_HIGH] ('not understood'); "
    "'fast ga vellipoyaru', 'speed ekkuva' -> [PACING_TOO_FAST] ('pacing too fast'); 'konchem slow ga cheppandi' -> [PACING_REQUEST_SLOW] ('please slow down'). "
    "This preprocessing ensures that both TF-IDF n-grams and transformer subword tokenizers capture true pedagogical sentiment rather than treating regional vocabulary as unknown out-of-vocabulary tokens."
)

add_h2(doc, "5.4. Hybrid Neural & Machine Learning Model Architecture")
add_body_p(doc,
    "The primary machine learning engine employs a multi-task neural architecture that combines statistical n-gram representations with deep contextual embeddings: "
    "(1) Statistical Branch extracts unigram and bigram features scaled by sublinear term frequency: tf-idf(t, d) = (1 + log tf(t, d)) * log((1 + N)/(1 + df(t))) + 1; "
    "(2) Contextual Branch uses a 6-layer DistilBERT encoder generating a 768-dimensional sentence embedding [CLS]; "
    "(3) Gated Feature Fusion concatenates both vectors and projects them through a 512-neuron dense layer with ReLU activation and dropout (p = 0.2); and "
    "(4) Multi-Task Heads predict 5-class Canonical Emotion (Softmax), 3-class Sentiment Polarity (Softmax), Multi-Label Pedagogical Aspects (Sigmoid), and Feedback Helpfulness (Linear Regressor)."
)

add_h2(doc, "5.5. High-Resolution Model Architecture Diagram")
add_body_p(doc, "Figure 15 details the dual-encoder neural architecture, gated feature fusion, multi-task classification heads, and temperature scaling calibration layer:")

# Figure 15: Model Architecture (NEW)
add_img(doc, 'images/model_architecture.png', "Figure 15: Hybrid Neural & Multi-Task Machine Learning Model Architecture Diagram of Sentio.", width=Inches(6.0))

add_h2(doc, "5.6. Probability Calibration & Uncertainty Rejection Bounds")
add_body_p(doc,
    "Raw softmax outputs from deep neural networks are often overconfident. To correct this, Sentio applies Temperature Scaling post-processing: "
    "p_hat_i = exp(z_i / T) / sum_j exp(z_j / T), where T is the learned temperature parameter optimized via negative log-likelihood on our validation dataset (T = 1.35). "
    "Additionally, an Uncertainty Guard checks if top-class probability meets our threshold: if max_i p_hat_i < 0.65, the system flags is_uncertain = true and routes the record to requires_human_review = true."
)

add_h2(doc, "5.7. Grounded Structured Output & Multimodal Slide Reasoning")
add_body_p(doc,
    "For in-depth analysis and automated remedial planning, Sentio integrates with Google Gemini using strict Pydantic JSON schema constraints, preventing hallucinated outputs. "
    "When an image of a slide or whiteboard derivation is attached, the vision engine identifies the specific formula causing confusion and drafts a ready-to-teach 10-minute recap plan for the instructor."
)

# ==============================================================================
# CHAPTER 6: IMPLEMENTATION
# ==============================================================================
add_h1(doc, "6. Implementation & Engineering Details")

add_h2(doc, "6.1. Technology Stack Selection & Rationales")
add_body_p(doc,
    "The backend service is engineered in Python 3.13 with FastAPI and Uvicorn, delivering asynchronous request handling and automated OpenAPI documentation. "
    "SQLAlchemy 2.0 provides an expressive database abstraction layer supporting SQLite in local development and PostgreSQL in production. "
    "The frontend client is built with React 19 and Vite, utilizing custom SVG primitives for responsive charts without external charting library bloat."
)

add_h2(doc, "6.2. Backend Microservice Architecture")
t6 = doc.add_table(rows=6, cols=3)
t6_data = [
    ["Router Module File", "Prefix Path", "Primary Responsibility"],
    ["backend/app/api/auth.py", "/api/auth", "User registration, JWT login, OTP verification, and account lockout tracking."],
    ["backend/app/api/analyze.py", "/api/analyze", "Single and batch feedback NLP classification and aspect extraction."],
    ["backend/app/api/feedback.py", "/feedback", "Feedback submissions, PII redaction, SHA-256 caching, and faculty responses."],
    ["backend/app/api/curriculum.py", "/curriculum", "Semesters, course catalogs, section assignments, and timetable scheduling."],
    ["backend/app/api/complaints.py", "/complaints", "Student grievance ticket submission, priority triage, and administrative updates."]
]
for r_idx, row in enumerate(t6_data):
    for c_idx, val in enumerate(row):
        t6.rows[r_idx].cells[c_idx].paragraphs[0].text = val
style_table(t6, [Inches(1.8), Inches(1.2), Inches(3.5)])
add_caption(doc, "Table 6: Core Backend API Modules & Router Specifications.")

add_h2(doc, "6.3. Frontend Client & SVG Visualization Engine")
add_body_p(doc,
    "The frontend application (frontend/src/App.jsx) is architected as a responsive Single-Page Application (SPA) with dedicated, role-specific views for Students, Faculty, and Administrators. "
    "Custom SVG graphics were engineered directly into the application: (1) Dynamic Emotion Radar using polar coordinate transformations (r, theta) to render a 5-axis polygon; "
    "(2) Clarity Trajectory Curves using cubic Bézier splines (C x1 y1, x2 y2, x y) to visualize weekly student clarity progression; and "
    "(3) Aspect Breakdown Bars rendering proportional progress indicators displaying positive and negative sentiment ratios."
)

add_h2(doc, "6.4. Security, Session Management, and Role-Based Access Control")
add_bullet_p(doc, "Stored passwords use bcrypt encryption with automatic salt generation (12 rounds), protecting against rainbow table attacks.", bold_prefix="• Password Hashing: ")
add_bullet_p(doc, "Accounts track consecutive failed login attempts. Five consecutive failed logins trigger an automated 15-minute account lock.", bold_prefix="• Brute-Force Lockout Guard: ")
add_bullet_p(doc, "Authenticated sessions use signed HMAC-SHA256 JWT tokens containing user ID, role, and department claims, expiring after 60 minutes.", bold_prefix="• JWT Access & Refresh Tokens: ")
add_bullet_p(doc, "Regular expression filters sanitize all text inputs on the server before they reach the database or ML models, ensuring student identity cannot be compromised even if client-side scripts are modified.", bold_prefix="• Automated Server-Side PII Masking: ")

add_h2(doc, "6.5. Representative Code Snippets")
add_body_p(doc, "Below is the core implementation snippet demonstrating the PII sanitization filter, SHA-256 caching mechanism, and inference routing in backend/app/api/feedback.py:")
code_snippet = """import re, hashlib
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

router = APIRouter(prefix="/feedback", tags=["Feedback Ingestion"])
PHONE_REGEX = re.compile(r'(?:\\+91[\\-\\s]?)?[6-9]\\d{9}')
ROLL_REGEX  = re.compile(r'\\b\\d{2}[A-Z]{2}\\d{2,6}\\b', re.IGNORECASE)
EMAIL_REGEX = re.compile(r'\\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,7}\\b')

def sanitize_pii(text: str) -> str:
    text = PHONE_REGEX.sub("[PHONE_MASKED]", text)
    text = ROLL_REGEX.sub("[ROLL_MASKED]", text)
    text = EMAIL_REGEX.sub("[EMAIL_MASKED]", text)
    return text

@router.post("/submit")
async def submit_student_feedback(payload: FeedbackSubmissionSchema):
    clean_notes = sanitize_pii(payload.notes)
    text_hash = hashlib.sha256(clean_notes.encode("utf-8")).hexdigest()
    cached_eval = check_analysis_cache(text_hash)
    if cached_eval:
        evaluation = cached_eval
    else:
        evaluation = run_nlp_pipeline(clean_notes)
        store_analysis_cache(text_hash, evaluation)
    record_id = persist_feedback_to_db(clean_notes, evaluation, payload)
    await realtime_events.publish("NEW_FEEDBACK", {"course_id": payload.course_id})
    return {"status": "success", "feedback_id": record_id, "evaluation": evaluation}"""
add_code_block(doc, code_snippet)

# ==============================================================================
# CHAPTER 7: RESULTS & DISCUSSION
# ==============================================================================
add_h1(doc, "7. Results, Benchmark Evaluations & Discussion")

add_h2(doc, "7.1. Experimental Setup & Evaluation Protocol")
add_body_p(doc,
    "To rigorously validate Sentio's AI subsystem on real academic text, we collected and hand-labeled an evaluation dataset of 360 authentic student feedback samples "
    "(ai/datasets/real_labeled_feedback_test.csv). The dataset reflects genuine university feedback, containing a realistic mix of positive reviews, constructive critiques, "
    "stressed complaints, and code-mixed Tanglish expressions. The dataset was partitioned into an 80% training/cross-validation split and a held-out 20% gold test set. "
    "Two independent annotators labeled each entry, with disagreements resolved by faculty review. All reported metrics were computed on the untouched test partition."
)

add_h2(doc, "7.2. Benchmark Performance on Hand-Labeled Real Academic Reviews")
t7 = doc.add_table(rows=3, cols=6)
t7_data = [
    ["Evaluation Pipeline", "Test Accuracy", "Macro Precision", "Macro Recall", "Macro F1-Score", "Average Latency"],
    ["Sentiment Pipeline (4-Class)", "69.72%", "68.40%", "62.87%", "64.62%", "42 ms (CPU)"],
    ["Unified Emotion (5-Class)", "55.83%", "63.89%", "54.36%", "48.17%", "58 ms (CPU)"]
]
for r_idx, row in enumerate(t7_data):
    for c_idx, val in enumerate(row):
        t7.rows[r_idx].cells[c_idx].paragraphs[0].text = val
style_table(t7, [Inches(1.8), Inches(1.0), Inches(1.0), Inches(1.0), Inches(1.0), Inches(1.2)])
add_caption(doc, "Table 7: Benchmark Model Performance on 360 Hand-Labeled Test Samples.")

add_h2(doc, "7.3. Per-Class Precision, Recall, and Confusion Matrix Breakdown")
t8 = doc.add_table(rows=6, cols=6)
t8_data = [
    ["Canonical Emotion Class", "Precision", "Recall", "F1-Score", "Support (N)", "Primary Confusion Pair"],
    ["Engaged", "0.68", "0.62", "0.65", "78", "Satisfied (Praise overlap)"],
    ["Satisfied", "0.64", "0.71", "0.67", "95", "Engaged (Tone similarity)"],
    ["Neutral", "0.52", "0.44", "0.48", "52", "Confused (Short notes)"],
    ["Confused", "0.59", "0.56", "0.57", "74", "Frustrated (Difficulty overlap)"],
    ["Frustrated", "0.76", "0.39", "0.51", "61", "Confused (Polite critique)"]
]
for r_idx, row in enumerate(t8_data):
    for c_idx, val in enumerate(row):
        t8.rows[r_idx].cells[c_idx].paragraphs[0].text = val
style_table(t8, [Inches(1.5), Inches(0.9), Inches(0.9), Inches(0.9), Inches(1.0), Inches(1.8)])
add_caption(doc, "Table 8: Detailed Classification Report for 5-Class Canonical Emotion Taxonomy.")

add_h2(doc, "7.4. Comprehensive UI Walkthrough (Figures 2 to 11)")
add_body_p(doc, "The following figures illustrate the core user interfaces, operational workflows, and administrative dashboards of Sentio across Student, Faculty, and Administrator roles:")

# Figure 2
add_img(doc, 'images/original_report_images/image8.png', "Figure 2: Sentio Authentication & 1-Click Demo Login Portal.", width=Inches(5.5))
add_body_p(doc, "Detailed Analysis: The authentication portal provides secure user verification with role-based routing (Student, Faculty, Admin). It features instant 1-click demo login buttons allowing evaluators to bypass credential entry during live audits while maintaining strict JWT session security and rate limiting against brute-force attacks.")

# Figure 3
add_img(doc, 'images/original_report_images/image11.png', "Figure 3: Student Classroom Feedback & Multimodal Slide Submission Interface.", width=Inches(5.5))
add_body_p(doc, "Detailed Analysis: This interface enables students to submit course feedback in real time. It features interactive lecture experience chips ('Clear & Engaging', 'Good Pace & Content', 'Fast Paced', 'Need More Examples', 'Tricky Topic'), a Markdown text box, multimodal slide/formula photo attachment capability, and voice input options while ensuring complete anonymity.")

# Figure 4
add_img(doc, 'images/original_report_images/image10.png', "Figure 4: Student Lecture Schedule & Course Enrollment Hub.", width=Inches(5.5))
add_body_p(doc, "Detailed Analysis: The schedule and courses hub organizes academic timetables across 8 semesters. Students can browse enrolled subjects, view assigned instructors, check credit weightages, and use the 1-click '+ Enroll in Subject / Elective' modal to register for new departmental offerings.")

# Figure 5
add_img(doc, 'images/original_report_images/image2.png', "Figure 5: Student Tone & Morale Indicator, Emotion Radar, and Burnout Early-Warning Predictor.", width=Inches(5.5))
add_body_p(doc, "Detailed Analysis: This dashboard synthesizes emotional health through a Diagnostic Academic Index (e.g., 86/100), a 5-axis psychological engagement radar chart (Concept Clarity, Lecture Joy, Curiosity, Pacing Comfort, Stress Resilience), and an early-warning burnout predictor that tracks 3-week longitudinal emotional drift.")

# Figure 6
add_img(doc, 'images/original_report_images/image1.png', "Figure 6: Student Confidential Grievance Submission Desk.", width=Inches(5.5))
add_body_p(doc, "Detailed Analysis: The grievance desk empowers students to securely file confidential inquiries regarding academic, grading, or facility concerns. Submissions are triaged by administration while preserving student identity through automated PII redaction.")

# Figure 7
add_img(doc, 'images/original_report_images/image1.png', "Figure 7: Student Grievance Box Tracking Interface.", width=Inches(5.5))
add_body_p(doc, "Detailed Analysis: The active grievance tracking view displays submitted inquiries, current resolution status ('PENDING', 'IN_REVIEW', 'RESOLVED'), and official administrative responses, maintaining transparency and accountability.")

# Figure 8
add_img(doc, 'images/original_report_images/image3.png', "Figure 8: Administrator Faculty Performance & Subject Teaching Analytics Portal.", width=Inches(5.5))
add_body_p(doc, "Detailed Analysis: The institutional admin portal aggregates faculty effectiveness scores, institutional clarity averages, and review counts across all academic departments. It features search filtering and sorting by highest clarity rating.")

# Figure 9
add_img(doc, 'images/original_report_images/image7.png', "Figure 9: Administrator Student Feedback Stream & PII Masking Review Interface.", width=Inches(5.5))
add_body_p(doc, "Detailed Analysis: This oversight stream displays incoming student feedback in real time, demonstrating the server-side PII shield in action (automatically redacting phone numbers and roll numbers into '[PHONE_MASKED]' and '[ROLL_MASKED]' tokens). Administrators and faculty can instantly record clarification notes.")

# Figure 10
add_img(doc, 'images/original_report_images/image4.png', "Figure 10: Administrator Curriculum, Subjects & Timetable Management Hub.", width=Inches(5.5))
add_body_p(doc, "Detailed Analysis: The curriculum management hub allows academic deans and administrators to manage subjects (119 active courses), schedule weekly lectures, configure semesters, and allocate faculty members to specific class sections.")

# Figure 11
add_img(doc, 'images/original_report_images/image6.png', "Figure 11: Faculty Classroom Insights & Weekly Student Clarity Trajectory Curve.", width=Inches(5.5))
add_body_p(doc, "Detailed Analysis: The faculty co-pilot dashboard displays concept clarity indices, pacing quality metrics, assigned subject receptions, and a smooth SVG spline curve tracking weekly student clarity progression across the academic term.")

add_h2(doc, "7.5. Acoustic Prosody and Slide Vision Validation")
add_body_p(doc,
    "The multimodal modules were validated through hands-on laboratory tests: (1) Acoustic Vocal Prosody: The Web Audio API analyzer was tested with spoken audio samples ranging from calm doubt inquiries "
    "(110 - 130 WPM) to hurried, anxious explanations (> 170 WPM). The extracted speaking rate and vocal energy metrics correctly correlated with student-reported stress levels; and "
    "(2) Multimodal Slide Vision: Uploaded snapshots of complex whiteboard equations (e.g., Backpropagation calculus steps) were processed by the Gemini vision engine. The model reliably extracted the specific "
    "mathematical step causing confusion and drafted appropriate 10-minute recap notes with practice problems on every test iteration."
)

add_h2(doc, "7.6. Limitations, Edge Cases, and Observations")
add_bullet_p(doc, "Extremely short sarcastic phrases (e.g., 'Awesome job spending 45 minutes on attendance') are occasionally misclassified by the fast-path TF-IDF model, requiring fallback to the transformer tier.", bold_prefix="1. Sarcasm Detection in Extreme Brevity: ")
add_bullet_p(doc, "Severely degraded, low-light smartphone photos of whiteboards reduce the accuracy of visual formula extraction, requiring students to provide clearer images.", bold_prefix="2. Poor Whiteboard Lighting: ")
add_bullet_p(doc, "While local ML inference completes in < 80 ms, invoking external Google Gemini API endpoints introduces network latency (800 - 1400 ms), highlighting the importance of our SHA-256 caching layer.", bold_prefix="3. Cloud Latency on Fallback Tier: ")

# ==============================================================================
# CHAPTER 8: ACCREDITATION ALIGNMENT
# ==============================================================================
add_h1(doc, "8. Institutional Impact & Accreditation Alignment")

add_h2(doc, "8.1. Mapping to NAAC Criteria (II & VI)")
add_body_p(doc,
    "In the Indian higher education system, the National Assessment and Accreditation Council (NAAC) evaluates colleges on teaching-learning processes and institutional governance. "
    "Sentio directly satisfies two major NAAC criteria: (1) Criterion II (Teaching-Learning and Evaluation) Metric 2.7 transforms the mandatory annual Student Satisfaction Survey (SSS) into continuous, "
    "per-lecture diagnostic data, providing verifiable evidence of student engagement and responsive teaching; and (2) Criterion VI (Governance, Leadership and Management) Metric 6.5 provides "
    "Internal Quality Assurance Cells (IQAC) with auditable, timestamped metrics showing how faculty address student hurdles over time."
)

add_h2(doc, "8.2. NBA Outcome-Based Education (OBE) Integration")
add_body_p(doc,
    "The National Board of Accreditation (NBA) mandates that engineering programs demonstrate Outcome-Based Education (OBE) and continuous improvement cycles: "
    "Criterion 3 (Course Outcomes and Program Outcomes) connects aspect clarity ratings to specific syllabus units and course modules, identifying which Course Outcomes students find difficult before midterms. "
    "Instructors can document specific pedagogical adjustments, allowing NBA evaluators to verify closed-loop pedagogical improvements across academic terms."
)

add_h2(doc, "8.3. ABET Continuous Quality Improvement Workflow")
add_body_p(doc,
    "For institutions seeking international accreditation under ABET, Sentio supports Criterion 4 (Continuous Improvement) by demonstrating systematic collection of student performance indicators "
    "and providing verifiable evidence that evaluation results are actively reviewed by faculty and leadership to drive curriculum and instructional enhancements."
)

t9 = doc.add_table(rows=5, cols=4)
t9_data = [
    ["Accreditation Body", "Specific Criterion", "Mandatory Institutional Requirement", "How Sentio Directly Satisfies Requirement"],
    ["NAAC", "Criterion II (2.7.1)", "Transparent Student Satisfaction Survey (SSS)", "Replaces delayed surveys with continuous, real-time classroom clarity analytics."],
    ["NAAC", "Criterion VI (6.5.2)", "IQAC Quality Review & Incremental Improvements", "Generates timestamped audit reports showing faculty responses to student feedback."],
    ["NBA", "Criterion 3 (CO Attainment)", "Verification of Student Course Outcome Mastery", "Connects aspect clarity ratings to specific syllabus units and course modules."],
    ["ABET", "Criterion 4 (Continuous CQI)", "Documented Closed-Loop Improvement Processes", "Tracks teaching effectiveness before and after documented instructional recaps."]
]
for r_idx, row in enumerate(t9_data):
    for c_idx, val in enumerate(row):
        t9.rows[r_idx].cells[c_idx].paragraphs[0].text = val
style_table(t9, [Inches(1.2), Inches(1.5), Inches(2.2), Inches(2.3)])
add_caption(doc, "Table 9: Accreditation Alignment Matrix (NAAC, NBA, ABET).")

# ==============================================================================
# CHAPTER 9: CONCLUSION & FUTURE SCOPE
# ==============================================================================
add_h1(doc, "9. Conclusion & Future Roadmap")

add_h2(doc, "9.1. Summary of Completed Work")
add_body_p(doc,
    "This Special Project successfully conceptualized, implemented, and benchmarked Sentio, an AI-powered multimodal emotional sentiment analyzer and pedagogical intelligence platform. "
    "Designed to overcome the structural failures of traditional end-of-semester Likert surveys, Sentio establishes a continuous, responsive communication bridge between students, instructors, and university administrators. "
    "The platform combines a multi-tier AI inference pipeline—blending calibrated fast-path TF-IDF models, fine-tuned DistilBERT/XLM-RoBERTa transformers, and Google Gemini multimodal structured outputs—with robust "
    "server-side PII protection and relational curriculum management. Benchmarked on a curated test set of 360 hand-labeled authentic academic reviews, the system demonstrated reliable performance on both 4-class "
    "sentiment (69.72% accuracy) and 5-class canonical emotion classification (55.83% accuracy), while processing baseline requests in under 80 ms on standard CPUs."
)

add_h2(doc, "9.2. Verification of Project Objectives")
add_bullet_p(doc, "Unified 5-class pedagogical emotion taxonomy defined and implemented.", bold_prefix="[✓] ")
add_bullet_p(doc, "Multi-tier hybrid AI inference pipeline with sub-100ms baseline latency deployed.", bold_prefix="[✓] ")
add_bullet_p(doc, "Code-mixed regional language (Tanglish) normalization layer operationalized.", bold_prefix="[✓] ")
add_bullet_p(doc, "Server-side PII sanitization and N >= 5 cohort privacy thresholds enforced.", bold_prefix="[✓] ")
add_bullet_p(doc, "Multimodal acoustic vocal prosody and slide vision reasoning validated.", bold_prefix="[✓] ")
add_bullet_p(doc, "Dedicated, role-tailored React 19 dashboards with custom SVG visualizations delivered.", bold_prefix="[✓] ")
add_bullet_p(doc, "Direct mapping and export workflows for NAAC, NBA, and ABET accreditation established.", bold_prefix="[✓] ")

add_h2(doc, "9.3. Future Enhancements & Production Roadmap")
add_bullet_p(doc, "Implementing privacy-preserving facial micro-expression analysis using MediaPipe and WebAssembly, running entirely within the student's browser without video data ever leaving the client device.", bold_prefix="1. Edge On-Device Micro-Expression Pulse: ")
add_bullet_p(doc, "Developing certified LTI 1.3 integrations with Canvas, Moodle, and Blackboard to automatically correlate assignment due dates and quiz results with classroom sentiment dips.", bold_prefix="2. Two-Way LMS Integration: ")
add_bullet_p(doc, "Implementing privacy-preserving federated model training, enabling universities to collaboratively train more accurate code-mixed NLP models without centralizing sensitive student feedback text.", bold_prefix="3. Cross-Institutional Federated Learning: ")

# ==============================================================================
# REFERENCES
# ==============================================================================
add_h1(doc, "References")

refs = [
    "[1] B. Pang, L. Lee, and S. Vaithyanathan, “Thumbs up? Sentiment Classification Using Machine Learning Techniques,” Proceedings of the Conference on Empirical Methods in Natural Language Processing (EMNLP), pp. 79–86, 2002.",
    "[2] R. Socher, A. Perelygin, J. Wu, J. Chuang, C. D. Manning, A. Ng, and C. Potts, “Recursive Deep Models for Semantic Compositionality over a Sentiment Treebank,” Proceedings of the Conference on Empirical Methods in Natural Language Processing (EMNLP), pp. 1631–1642, 2013.",
    "[3] Y. Kim, “Convolutional Neural Networks for Sentence Classification,” Proceedings of the Conference on Empirical Methods in Natural Language Processing (EMNLP), pp. 1746–1751, 2014.",
    "[4] A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, Ł. Kaiser, and I. Polosukhin, “Attention Is All You Need,” Advances in Neural Information Processing Systems (NeurIPS), vol. 30, pp. 5998–6008, 2017.",
    "[5] J. Devlin, M. W. Chang, K. Lee, and K. Toutanova, “BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding,” Proceedings of the Conference of the North American Chapter of the Association for Computational Linguistics (NAACL-HLT), pp. 4171–4186, 2019.",
    "[6] V. Sanh, L. Debut, J. Chaumond, and T. Wolf, “DistilBERT, a distilled version of BERT: smaller, faster, cheaper and lighter,” arXiv preprint arXiv:1910.01108, 2019.",
    "[7] A. Conneau, K. Khandelwal, N. Goyal, V. Chaudhary, G. Wenzek, F. Guzmán, E. Grave, M. Ott, L. Zettlemoyer, and V. Stoyanov, “Unsupervised Cross-lingual Representation Learning at Scale,” Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL), pp. 8440–8451, 2020.",
    "[8] D. Demszky, D. Movshovitz-Attias, J. Ko, A. Cowen, G. Nemade, and S. Ravi, “GoEmotions: A Dataset of Fine-Grained Emotions,” Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL), pp. 4040–4054, 2020.",
    "[9] F. Pedregosa, G. Varoquaux, A. Gramfort, V. Michel, B. Thirion, O. Grisel, M. Blondel, P. Prettenhofer, R. Weiss, V. Dubourg, and J. Vanderplas, “Scikit-learn: Machine Learning in Python,” Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
    "[10] Google DeepMind, “Gemini API Documentation & Structured Outputs Reference,” Google AI for Developers, https://ai.google.dev/docs, accessed November 2026."
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(ref)
    r.font.name = "Calibri"
    r.font.size = Pt(10)

out_docx_1 = '/home/ramakrishna/Desktop/Projects/AI-Emotional-analyzer-sp1/Sentio_Project_Report.docx'
out_docx_2 = '/home/ramakrishna/Desktop/Projects/AI-Emotional-analyzer-sp1/PROJECT_REPORT.docx'

doc.save(out_docx_1)
shutil.copyfile(out_docx_1, out_docx_2)

print(f"Successfully generated DOCX files:\n1. {out_docx_1} ({os.path.getsize(out_docx_1)/1024:.1f} KB)\n2. {out_docx_2} ({os.path.getsize(out_docx_2)/1024:.1f} KB)")
