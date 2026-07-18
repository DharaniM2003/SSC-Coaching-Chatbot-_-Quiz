import os
import random
import json
import gradio as gr
import pdfplumber
from fpdf import FPDF

# ---------------- CONFIG ---------------- #
SYLLABUS_PDF = "syllabus.pdf"
HISTORY_FILE = "history.json"

# ---------------- HELPERS ---------------- #
def load_pdf_text():
    text = ""
    if os.path.exists(SYLLABUS_PDF):
        with pdfplumber.open(SYLLABUS_PDF) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    return text if text else "SSC Syllabus not found."

def save_history(entry):
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w") as f:
            json.dump([], f)
    with open(HISTORY_FILE, "r") as f:
        data = json.load(f)
    data.append(entry)
    with open(HISTORY_FILE, "w") as f:
        json.dump(data, f)

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, "r") as f:
        return json.load(f)

def export_pdf(history):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, "SSC Chatbot & Quiz History", ln=True, align="C")
    pdf.ln(10)
    for item in history:
        pdf.multi_cell(0, 10, f"- {item}")
    filename = "ssc_history.pdf"
    pdf.output(filename)
    return filename

# ---------------- CHATBOT (OFFLINE) ---------------- #
def chatbot(user_input):
    syllabus_text = load_pdf_text().lower()

    if "math" in user_input.lower():
        answer = "📘 Math covers Arithmetic, Algebra, Geometry, and Statistics."
    elif "english" in user_input.lower():
        answer = "📘 English includes Grammar, Vocabulary, Comprehension, and Sentence Correction."
    elif "reasoning" in user_input.lower():
        answer = "📘 Reasoning has Analogy, Coding-Decoding, Puzzles, and Blood Relations."
    elif "gk" in user_input.lower() or "general knowledge" in user_input.lower():
        answer = "📘 GK includes History, Geography, Polity, Economy, and Science."
    elif "hi" in user_input.lower() or "hello" in user_input.lower():
        answer = "👋 Hello! I am your SSC Assistant. Ask me about syllabus, quiz, or history."
    else:
        # fallback: show syllabus snippet
        answer = f"I couldn’t find a direct answer. But here’s part of the syllabus:\n\n{syllabus_text[:300]}..."

    save_history(f"Q: {user_input} → A: {answer}")
    return answer

# ---------------- QUIZ BANK ---------------- #
QUIZ_BANK = {
    "Math": [
        ("What is 12 + 18?", ["28", "30", "32", "26"], "b"),
        ("Square root of 144?", ["10", "11", "12", "13"], "c"),
    ],
    "English": [
        ("Choose the synonym of 'Rapid'", ["Fast", "Slow", "Weak", "Lazy"], "a"),
        ("Fill in the blank: She ___ to school daily.", ["go", "goes", "gone", "going"], "b"),
    ],
    "Reasoning": [
        ("Which comes next in the series? 2, 4, 8, 16, ?", ["18", "24", "32", "20"], "c"),
        ("If CAT = 3120, then DOG = ?", ["4157", "4156", "4167", "3156"], "b"),
    ],
    "GK": [
        ("Who is known as the Father of the Nation (India)?", ["Nehru", "Gandhi", "Ambedkar", "Bose"], "b"),
        ("Which planet is known as the Red Planet?", ["Earth", "Venus", "Mars", "Jupiter"], "c"),
    ],
}

def generate_quiz(topic):
    topic = topic.strip().title()
    if topic not in QUIZ_BANK:
        return f"❌ No quiz found for '{topic}'. Try Math, English, Reasoning, or GK.", ""
    q, opts, ans = random.choice(QUIZ_BANK[topic])
    question = f"Question: {q}\n" + "\n".join([f"{chr(97+i)}) {opt}" for i, opt in enumerate(opts)])
    save_history(f"Quiz Generated on {topic}: {q}")
    return f"{question}\n\n⏳ You have 10 seconds!", ans

# ---------------- ANSWER CHECK ---------------- #
def check_answer(user_ans, correct):
    if not correct:
        return "⚠️ Please generate a quiz first!"
    if user_ans.strip().lower() == correct.strip().lower():
        result = "✅ Correct!"
    else:
        result = f"❌ Wrong! Correct Answer: {correct}"
    save_history(f"Quiz Answer: {user_ans} → {result}")
    return result

# ---------------- HISTORY ---------------- #
def show_history():
    history = load_history()
    return "\n".join(history)

# ---------------- PDF EXPORT ---------------- #
def download_pdf():
    history = load_history()
    file = export_pdf(history)
    return file

# ---------------- GRADIO UI ---------------- #
with gr.Blocks() as demo:
    gr.Markdown("## 📘 SSC Coaching Chatbot + Quiz ")

    with gr.Tab("Chatbot"):
        user_in = gr.Textbox(label="Ask your question")
        chat_out = gr.Textbox(label="Answer")
        btn_chat = gr.Button("Ask")
        btn_chat.click(chatbot, user_in, chat_out)

    with gr.Tab("Quiz"):
        topic_in = gr.Textbox(label="Enter Topic (Math / English / Reasoning / GK)")
        quiz_out = gr.Textbox(label="Generated Quiz")
        correct_ans = gr.State()
        btn_quiz = gr.Button("Generate Quiz")
        btn_quiz.click(generate_quiz, topic_in, [quiz_out, correct_ans])

        user_ans = gr.Textbox(label="Your Answer (a/b/c/d)")
        result_out = gr.Textbox(label="Result")
        btn_check = gr.Button("Check Answer")
        btn_check.click(check_answer, [user_ans, correct_ans], result_out)

    with gr.Tab("History"):
        history_out = gr.Textbox(label="Past Q&A and Quizzes", lines=15)
        btn_history = gr.Button("Show History")
        btn_history.click(show_history, outputs=history_out)

        pdf_btn = gr.Button("Download PDF")
        pdf_file = gr.File()
        pdf_btn.click(download_pdf, outputs=pdf_file)

demo.launch()
