import gradio as gr
import requests
import re
import os


# =========================================================
# 🔑 API KEY
# =========================================================

api_key = "حطي المفتاح هنا"


# =========================================================
# 🤖 AI
# =========================================================

def ask_ai(prompt):

    if not api_key or api_key == "حطي المفتاح هنا":
        return None, "❌ ضعي API Key في مكانه أعلى الكود."

    try:

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",

            headers={
                "Authorization": "Bearer " + api_key,
                "Content-Type": "application/json"
            },

            json={
                "model": "openrouter/free",

                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                "temperature": 0.2,
                "max_tokens": 2000,

                # Do not return reasoning to the user
                "reasoning": {
                    "exclude": True
                }
            },

            timeout=60
        )

        if response.status_code != 200:

            try:
                error_data = response.json()
            except Exception:
                error_data = response.text

            return (
                None,
                f"API Error {response.status_code}: {error_data}"
            )

        data = response.json()

        choices = data.get("choices")

        if not isinstance(choices, list) or len(choices) == 0:
            return None, "الـAI لم يرجع إجابة."

        first = choices[0]

        if not isinstance(first, dict):
            return None, "الـAI رجع استجابة غير صحيحة."

        message = first.get("message")

        text = None

        if isinstance(message, dict):

            content = message.get("content")

            if isinstance(content, str):
                text = content.strip()

        if not text:

            alternative = first.get("text")

            if isinstance(alternative, str):
                text = alternative.strip()

        if not text:
            return None, "الـAI رجع ردًا فارغًا. حاولي مرة ثانية."

        return text, ""

    except requests.exceptions.Timeout:

        return None, "⏳ الـAI أخذ وقتًا طويلًا. حاولي مرة ثانية."

    except requests.exceptions.RequestException as e:

        return None, f"🌐 مشكلة في الاتصال بالـAI: {e}"

    except Exception as e:

        return None, f"❌ حدث خطأ: {type(e).__name__}: {e}"


# =========================================================
# 🌐 LANGUAGE
# =========================================================

def change_language(language):

    if language == "🇦🇪 العربية":

        return "### مرحبًا! أنا ديما، رفيقتك الذكية للدراسة ❤️"

    return "### Welcome! I'm Dima, your AI study companion ❤️"


# =========================================================
# 🤖 ASK DIMA
# =========================================================

def ask_dima(question, language):

    if not question or not question.strip():

        if language == "🇦🇪 العربية":
            return "⚠️ اكتبي سؤالك أولًا."

        return "⚠️ Please write your question first."

    if language == "🇦🇪 العربية":

        prompt = f"""
You are Dima, an AI study assistant for Tawjihi students.

Answer the student's question in clear Arabic.

IMPORTANT:
Return ONLY the final answer.
Do not show reasoning.
Do not show a thinking process.
Do not write "analysis".
Do not describe how you generated the answer.

Student question:
{question}
"""

    else:

        prompt = f"""
You are Dima, an AI study assistant for Tawjihi students.

Answer the student's question in clear English.

IMPORTANT:
Return ONLY the final answer.
Do not show reasoning.
Do not show a thinking process.
Do not write "analysis".
Do not describe how you generated the answer.

Student question:
{question}
"""

    answer, error = ask_ai(prompt)

    if error:
        return f"❌ {error}"

    return answer


# =========================================================
# ✨ PRACTICE
# =========================================================

def generate_practice(subject, level, language):

    # English subject
    if subject == "English":

        prompt = f"""
Create ONE English practice question for a Tawjihi student.

Subject: English
Level: {level}

IMPORTANT:
- Write the entire question in English.
- Do NOT use Arabic.
- Do NOT show reasoning.
- Do NOT show analysis.
- Do NOT describe your thinking.
- Do NOT write an introduction.
- Return ONLY the practice question.
"""

    # Arabic subject
    elif subject == "Arabic":

        prompt = f"""
أنشئ سؤال تدريب واحد في اللغة العربية لطالب توجيهي.

المستوى: {level}

مهم جدًا:
- اكتب السؤال بالكامل باللغة العربية.
- لا تستخدم الإنجليزية.
- لا تعرض التفكير أو التحليل.
- لا تكتب مقدمة.
- أعد السؤال فقط.
"""

    # Other subjects in Arabic
    elif language == "🇦🇪 العربية":

        prompt = f"""
أنشئ سؤال تدريب واحد لطالب توجيهي.

المادة: {subject}
المستوى: {level}

مهم جدًا:
- اكتب السؤال بالكامل باللغة العربية.
- لا تعرض التفكير أو التحليل.
- لا تكتب مقدمة.
- أعد السؤال فقط.
"""

    # Other subjects in English
    else:

        prompt = f"""
Create ONE practice question for a Tawjihi student.

Subject: {subject}
Level: {level}

Write the entire question in English.

IMPORTANT:
- Return ONLY the practice question.
- Do NOT show reasoning.
- Do NOT show analysis.
- Do NOT describe your thinking.
- Do not give the answer.
"""

    answer, error = ask_ai(prompt)

    if error:
        return f"❌ {error}"

    return answer


def check_practice(
    subject,
    level,
    question,
    student_answer,
    language
):

    if not question or not question.strip():

        return "⚠️ Generate a question first."

    if not student_answer or not student_answer.strip():

        return "⚠️ Write your answer first."

    if subject == "English":

        answer_language = "English"

    elif subject == "Arabic":

        answer_language = "Arabic"

    elif language == "🇦🇪 العربية":

        answer_language = "Arabic"

    else:

        answer_language = "English"

    prompt = f"""
You are a Tawjihi study assistant.

Subject: {subject}
Level: {level}

Question:
{question}

Student answer:
{student_answer}

Check the student's answer.

Tell the student whether the answer is correct.

If it is correct:
- Say it is correct.
- Give a short explanation.

If it is incorrect:
- Say it is incorrect.
- Give the correct answer.
- Give a short explanation.

IMPORTANT:
Return ONLY the final feedback.
Do not show reasoning.
Do not show analysis.
Do not describe your thinking.

Write the feedback in {answer_language}.
"""

    answer, error = ask_ai(prompt)

    if error:
        return f"❌ {error}"

    return answer


# =========================================================
# 🎯 CREATE QUIZ
# =========================================================

def create_quiz(subject, level, language):

    # =====================================================
    # 🌐 FORCE THE CORRECT LANGUAGE
    # =====================================================

    if subject == "Arabic":

        quiz_language = "Arabic"

        language_instruction = """
VERY IMPORTANT:
This is an ARABIC LANGUAGE subject.

ALL 5 QUESTIONS MUST BE WRITTEN IN ARABIC.

ALL FOUR ANSWER CHOICES FOR EVERY QUESTION MUST BE
WRITTEN IN ARABIC.

DO NOT WRITE THE QUESTIONS IN ENGLISH.

DO NOT WRITE THE ANSWER CHOICES IN ENGLISH.

DO NOT translate Arabic questions into English.

Use Arabic script throughout the entire quiz.

The only Latin characters allowed are:
QUESTION
A)
B)
C)
D)
ANSWER

The actual question and answer text MUST be Arabic.
"""

    elif subject == "English":

        quiz_language = "English"

        language_instruction = """
This is an ENGLISH subject.

ALL questions and answer choices MUST be written in English.
Do not write the actual questions or choices in Arabic.
"""

    else:

        if language == "🇦🇪 العربية":

            quiz_language = "Arabic"

            language_instruction = """
Write the questions and answer choices in Arabic.
Do not write the actual question text in English.
"""

        else:

            quiz_language = "English"

            language_instruction = """
Write the questions and answer choices in English.
Do not write the actual question text in Arabic.
"""


    # =====================================================
    # 🤖 PROMPT
    # =====================================================

    prompt = f"""
Create EXACTLY 5 multiple-choice questions for Tawjihi students.

Subject: {subject}
Level: {level}

{language_instruction}

IMPORTANT:
Return ONLY the 5 questions.
Do NOT show reasoning.
Do NOT show analysis.
Do NOT describe your thinking.
Do NOT write an introduction.
Do NOT write a conclusion.
Do NOT add explanations.

Use EXACTLY this structure:

QUESTION 1: [question]
A) [choice]
B) [choice]
C) [choice]
D) [choice]
ANSWER: A

QUESTION 2: [question]
A) [choice]
B) [choice]
C) [choice]
D) [choice]
ANSWER: B

QUESTION 3: [question]
A) [choice]
B) [choice]
C) [choice]
D) [choice]
ANSWER: C

QUESTION 4: [question]
A) [choice]
B) [choice]
C) [choice]
D) [choice]
ANSWER: D

QUESTION 5: [question]
A) [choice]
B) [choice]
C) [choice]
D) [choice]
ANSWER: A

RULES:
- Exactly 5 questions.
- Exactly 4 choices per question.
- Choices MUST be A), B), C), D).
- ANSWER must contain only A, B, C, or D.
- No explanations.
- No reasoning.
- No analysis.
"""


    # =====================================================
    # 🚀 SEND TO AI
    # =====================================================

    text, error = ask_ai(prompt)

    if error:
        return None, error

    if not text or not text.strip():

        return (
            None,
            "الـAI رجع ردًا فارغًا. حاولي مرة ثانية."
        )

    text = text.strip()


    # =====================================================
    # 🔍 EXTRACT QUESTIONS
    # =====================================================

    blocks = re.split(
        r"QUESTION\s*\d+\s*:",
        text,
        flags=re.IGNORECASE
    )

    questions = []


    for block in blocks[1:]:

        lines = [
            line.strip()
            for line in block.splitlines()
            if line.strip()
        ]

        if not lines:
            continue


        question_text = lines[0]

        options = []

        correct_letter = None


        for line in lines[1:]:

            # ---------------------------------------------
            # OPTIONS
            # ---------------------------------------------

            option_match = re.match(
                r"^([ABCD])\s*[\)\.]\s*(.+)$",
                line,
                flags=re.IGNORECASE
            )

            if option_match:

                options.append(
                    option_match.group(2).strip()
                )

                continue


            # ---------------------------------------------
            # ANSWER
            # ---------------------------------------------

            answer_match = re.match(
                r"^ANSWER\s*:\s*([ABCD])",
                line,
                flags=re.IGNORECASE
            )

            if answer_match:

                correct_letter = (
                    answer_match.group(1).upper()
                )


        # =================================================
        # VALID QUESTION
        # =================================================

        if (
            len(options) == 4
            and correct_letter in ["A", "B", "C", "D"]
        ):

            # ---------------------------------------------
            # 🔤 ARABIC LANGUAGE CHECK
            # ---------------------------------------------

            if subject == "Arabic":

                combined_text = (
                    question_text + " " +
                    " ".join(options)
                )

                arabic_characters = len(
                    re.findall(
                        r"[\u0600-\u06FF]",
                        combined_text
                    )
                )

                latin_characters = len(
                    re.findall(
                        r"[A-Za-z]",
                        combined_text
                    )
                )

                # If the actual content is mostly English,
                # reject this question.

                if (
                    latin_characters > arabic_characters
                    or arabic_characters < 5
                ):

                    continue


            # ---------------------------------------------
            # SAVE QUESTION
            # ---------------------------------------------

            correct_index = (
                ord(correct_letter) - ord("A")
            )

            questions.append({

                "question": question_text,

                "options": options,

                "answer": correct_index

            })


    # =====================================================
    # ❌ NOT ENOUGH QUESTIONS
    # =====================================================

    if len(questions) < 5:

        if subject == "Arabic":

            return (
                None,
                "لم يتم إنشاء 5 أسئلة عربية بشكل صحيح. "
                "حاولي مرة ثانية."
            )

        return (
            None,
            "الـAI لم يُرجع 5 أسئلة بالتنسيق الصحيح. "
            "حاولي مرة ثانية."
        )


    # =====================================================
    # ✅ SUCCESS
    # =====================================================

    return questions[:5], ""


# =========================================================
# ▶️ START QUIZ
# =========================================================

def start_quiz(subject, level, language):

    quiz_data, error = create_quiz(
        subject,
        level,
        language
    )

    if error:

        return (
            f"## ❌ {error}",

            gr.update(
                choices=[],
                value=None,
                visible=False
            ),

            gr.update(visible=False),

            gr.update(visible=False),

            [],

            0,

            0
        )

    q = quiz_data[0]

    if language == "🇦🇪 العربية":

        question_text = f"""
## السؤال 1 من 5

### {q["question"]}
"""

        answer_label = "🔘 اختاري إجابتك"

    else:

        question_text = f"""
## Question 1 of 5

### {q["question"]}
"""

        answer_label = "🔘 Choose your answer"

    return (
        question_text,

        gr.update(
            choices=q["options"],
            value=None,
            label=answer_label,
            visible=True
        ),

        gr.update(
            visible=True
        ),

        gr.update(
            visible=False
        ),

        quiz_data,

        0,

        0
    )


# =========================================================
# ✅ CHECK QUIZ ANSWER
# =========================================================

def check_quiz_answer(
    quiz_data,
    question_number,
    selected_answer,
    score,
    language
):

    if not quiz_data:

        return (
            "⚠️ Start the quiz first.",
            score,
            gr.update(visible=False)
        )

    if selected_answer is None:

        if language == "🇦🇪 العربية":

            return (
                "⚠️ اختاري إجابة أولًا.",
                score,
                gr.update(visible=False)
            )

        return (
            "⚠️ Choose an answer first.",
            score,
            gr.update(visible=False)
        )

    q = quiz_data[question_number]

    try:

        selected_index = q["options"].index(
            selected_answer
        )

    except ValueError:

        return (
            "❌ حدث خطأ في الإجابة.",
            score,
            gr.update(visible=False)
        )

    correct_index = q["answer"]

    if selected_index == correct_index:

        if language == "🇦🇪 العربية":

            return (
                "## ✅ إجابة صحيحة! أحسنتِ 🎉",
                score + 1,
                gr.update(visible=True)
            )

        return (
            "## ✅ Correct! Great job! 🎉",
            score + 1,
            gr.update(visible=True)
        )

    correct_answer = q["options"][correct_index]

    if language == "🇦🇪 العربية":

        return (
            f"""
## ❌ إجابة خاطئة

الإجابة الصحيحة هي:

**{correct_answer}**
""",
            score,
            gr.update(visible=True)
        )

    return (
        f"""
## ❌ Incorrect

The correct answer is:

**{correct_answer}**
""",
        score,
        gr.update(visible=True)
    )


# =========================================================
# ➡️ NEXT QUESTION
# =========================================================

def next_question(
    quiz_data,
    question_number,
    score,
    language
):

    next_number = question_number + 1

    if next_number >= len(quiz_data):

        percentage = round(
            (score / len(quiz_data)) * 100
        )

        if language == "🇦🇪 العربية":

            final_text = f"""
# 🏆 انتهى الاختبار!

## نتيجتك: {score} / {len(quiz_data)}

### 📊 النسبة: {percentage}%
"""

        else:

            final_text = f"""
# 🏆 Quiz Finished!

## Your score: {score} / {len(quiz_data)}

### 📊 Percentage: {percentage}%
"""

        return (
            final_text,

            gr.update(
                choices=[],
                value=None,
                visible=False
            ),

            gr.update(visible=False),

            "",

            next_number
        )

    q = quiz_data[next_number]

    if language == "🇦🇪 العربية":

        question_text = f"""
## السؤال {next_number + 1} من 5

### {q["question"]}
"""

        answer_label = "🔘 اختاري إجابتك"

    else:

        question_text = f"""
## Question {next_number + 1} of 5

### {q["question"]}
"""

        answer_label = "🔘 Choose your answer"

    return (
        question_text,

        gr.update(
            choices=q["options"],
            value=None,
            label=answer_label,
            visible=True
        ),

        gr.update(visible=False),

        "",

        next_number
    )


# =========================================================
# 🌸 DIMA
# =========================================================

dima_html = """
<div style="text-align:center; padding:15px;">

<div style="
width:200px;
height:280px;
margin:auto;
position:relative;
">

<div style="
position:absolute;
top:5px;
left:25px;
width:150px;
height:205px;
background:#B97842;
border-radius:80px 80px 60px 60px;
"></div>

<div style="
position:absolute;
top:40px;
left:50px;
width:100px;
height:125px;
background:#F8D8C8;
border-radius:55px;
z-index:2;
">

<div style="
position:absolute;
top:45px;
left:25px;
width:9px;
height:9px;
background:#35251F;
border-radius:50%;
"></div>

<div style="
position:absolute;
top:45px;
right:25px;
width:9px;
height:9px;
background:#35251F;
border-radius:50%;
"></div>

<div style="
position:absolute;
top:76px;
left:35px;
width:30px;
height:15px;
border-bottom:4px solid #9B5555;
border-radius:0 0 30px 30px;
"></div>

</div>

<div style="
position:absolute;
top:160px;
left:35px;
width:130px;
height:95px;
background:#F3A5B8;
border-radius:35px 35px 15px 15px;
"></div>

</div>

<h1>🌸 Welcome to Learnova</h1>

<h2>Hi! I'm Dima 👋</h2>

<p>Your AI Study Companion</p>

<p style="opacity:.7;">
Created &amp; Developed by Dima Mousa
</p>

</div>
"""


# =========================================================
# 🎓 LEARNOVA APP
# =========================================================

with gr.Blocks(
    title="Learnova"
) as learnova_app:

    gr.HTML(dima_html)

    language = gr.Radio(
        choices=[
            "🇬🇧 English",
            "🇦🇪 العربية"
        ],
        label="🌐 Choose your language / اختر لغتك",
        value="🇬🇧 English"
    )

    dima_message = gr.Markdown(
        "### Welcome! I'm Dima, your AI study companion ❤️"
    )

    with gr.Tabs():

        # =================================================
        # 🤖 ASK DIMA
        # =================================================

        with gr.Tab("🤖 Ask Dima / اسأل ديما"):

            gr.Markdown(
                "## 🤖 Ask Dima\n"
                "Ask your study question and Dima will answer."
            )

            ask_question = gr.Textbox(
                label="Your Question / سؤالك",
                placeholder="Write your study question here...",
                lines=4
            )

            ask_button = gr.Button(
                "🤖 Ask Dima",
                variant="primary"
            )

            ask_result = gr.Markdown()

            ask_button.click(
                ask_dima,
                inputs=[
                    ask_question,
                    language
                ],
                outputs=ask_result
            )

        # =================================================
        # 🎯 QUIZ
        # =================================================

        with gr.Tab("🎯 Quiz / الكويز"):

            gr.Markdown("# 🎯 Learnova Quiz")

            gr.Markdown(
                "### 🤖 AI-powered Tawjihi Quiz"
            )

            quiz_subject = gr.Dropdown(
                choices=[
                    "Mathematics",
                    "Biology",
                    "Chemistry",
                    "Physics",
                    "English",
                    "Arabic"
                ],
                label="📚 Subject / المادة",
                value="Mathematics"
            )

            quiz_level = gr.Dropdown(
                choices=[
                    "Beginner",
                    "Intermediate",
                    "Advanced"
                ],
                label="🎯 Level / المستوى",
                value="Intermediate"
            )

            create_quiz_button = gr.Button(
                "✨ Create Quiz",
                variant="primary"
            )

            quiz_question = gr.Markdown()

            quiz_answer = gr.Radio(
                choices=[],
                label="🔘 Choose your answer / اختاري إجابتك",
                visible=False
            )

            quiz_check_button = gr.Button(
                "✅ Check Answer / تحقق من الإجابة",
                visible=False
            )

            quiz_result = gr.Markdown()

            quiz_next_button = gr.Button(
                "➡️ Next Question / السؤال التالي",
                visible=False
            )

            quiz_data = gr.State([])

            quiz_number = gr.State(0)

            quiz_score = gr.State(0)

            create_quiz_button.click(
                start_quiz,

                inputs=[
                    quiz_subject,
                    quiz_level,
                    language
                ],

                outputs=[
                    quiz_question,
                    quiz_answer,
                    quiz_check_button,
                    quiz_next_button,
                    quiz_data,
                    quiz_number,
                    quiz_score
                ]
            )

            quiz_check_button.click(
                check_quiz_answer,

                inputs=[
                    quiz_data,
                    quiz_number,
                    quiz_answer,
                    quiz_score,
                    language
                ],

                outputs=[
                    quiz_result,
                    quiz_score,
                    quiz_next_button
                ]
            )

            quiz_next_button.click(
                next_question,

                inputs=[
                    quiz_data,
                    quiz_number,
                    quiz_score,
                    language
                ],

                outputs=[
                    quiz_question,
                    quiz_answer,
                    quiz_next_button,
                    quiz_result,
                    quiz_number
                ]
            )

        # =================================================
        # ✨ PRACTICE
        # =================================================

        with gr.Tab("✨ Practice / التدريب"):

            gr.Markdown("# ✨ Learnova Practice")

            practice_subject = gr.Dropdown(
                choices=[
                    "Mathematics",
                    "Biology",
                    "Chemistry",
                    "Physics",
                    "English",
                    "Arabic"
                ],
                label="📚 Subject / المادة",
                value="English"
            )

            practice_level = gr.Dropdown(
                choices=[
                    "Beginner",
                    "Intermediate",
                    "Advanced"
                ],
                label="🎯 Level / المستوى",
                value="Intermediate"
            )

            generate_button = gr.Button(
                "✨ Generate Question",
                variant="primary"
            )

            practice_question = gr.Markdown()

            student_answer = gr.Textbox(
                label="✏️ Your Answer / إجابتك",
                lines=3
            )

            check_practice_button = gr.Button(
                "✅ Check My Answer"
            )

            practice_result = gr.Markdown()

            generate_button.click(
                generate_practice,

                inputs=[
                    practice_subject,
                    practice_level,
                    language
                ],

                outputs=practice_question
            )

            check_practice_button.click(
                check_practice,

                inputs=[
                    practice_subject,
                    practice_level,
                    practice_question,
                    student_answer,
                    language
                ],

                outputs=practice_result
            )

    # =====================================================
    # 🌐 LANGUAGE MESSAGE
    # =====================================================

    language.change(
        change_language,
        inputs=language,
        outputs=dima_message
    )

    # =====================================================
    # ❤️ FOOTER
    # =====================================================

    gr.Markdown(
        "---\n\n"
        "**Created & Developed by Dima Mousa** ❤️"
    )


# =========================================================
# 🚀 LAUNCH
# =========================================================

learnova_app.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 10000))
)
