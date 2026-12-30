import re
import smtplib
from email.message import EmailMessage
from difflib import SequenceMatcher

import pandas as pd
import streamlit as st

# ---------------------------------------------------------
# Thyroid Health Assistant - Streamlit version
# Educational information only; not a diagnostic tool.
# ---------------------------------------------------------

st.set_page_config(
    page_title="Thyroid Health Assistant",
    page_icon="🩺",

    layout="centered"
)

# Larger fonts and clearer contrast
st.markdown("""
<style>
html, body, [class*="css"] { font-size: 18px !important; }
p, label, li, .stMarkdown, .stText { font-size: 18px !important; line-height: 1.6 !important; }
h1 { font-size: 2.2rem !important; color: #12345a !important; }
h2 { font-size: 1.8rem !important; color: #174a70 !important; }
input, textarea { font-size: 17px !important; }
button { font-size: 16px !important; font-weight: 600 !important; }
[data-testid="stChatMessage"] { border-radius: 12px; padding: 12px; }
</style>
""", unsafe_allow_html=True)

# Registration form: sends only a confirmation email; does not save patient details.
st.subheader("📝 Patient Registration")
st.caption("Enter only your name and email. Do not enter private medical details here.")
with st.form("patient_registration"):
    patient_name = st.text_input("Patient name")
    patient_email = st.text_input("Email address")
    consent = st.checkbox("I agree to receive a registration confirmation email.")
    register = st.form_submit_button("Register", use_container_width=True)

if register:
    if not patient_name.strip() or not patient_email.strip() or "@" not in patient_email:
        st.error("Please enter a name and a valid email address.")
    elif not consent:
        st.warning("Please give consent before sending the email.")
    else:
        try:
            sender = st.secrets["email"]["sender"]
            app_password = st.secrets["email"]["app_password"]
            smtp_server = st.secrets["email"].get("smtp_server", "smtp.gmail.com")
            smtp_port = int(st.secrets["email"].get("smtp_port", 465))

            message = EmailMessage()
            message["Subject"] = "Thyroid Health Assistant - Registration Confirmation"
            message["From"] = sender
            message["To"] = patient_email.strip()
            message.set_content(
                f"Hello {patient_name.strip()},\n\n"
                "Your registration for the Thyroid Health Assistant was received.\n\n"
                "This chatbot provides general educational information only. "
                "It does not diagnose conditions or recommend medicines. "
                "Please consult a qualified healthcare professional for personal medical advice.\n\n"
                "Thank you,\nThyroid Health Assistant"
            )
            with smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=20) as server:
                server.login(sender, app_password)
                server.send_message(message)
            st.success("Registration successful. A confirmation email has been sent.")
        except KeyError:
            st.error("Email settings are not configured in Streamlit Cloud Secrets yet.")
        except Exception:
            st.error("Email could not be sent. Please check the email configuration.")

RECORDS = [
    {
        "category": "Overview",
        "question": "What is thyroid gland?",
        "keywords": "thyroid gland neck butterfly hormone",
        "answer": (
            "The thyroid is a small, butterfly-shaped gland at the front of the neck. "
            "It produces hormones that help regulate how the body uses energy and "
            "supports several body functions."
        ),
        "source": "NIDDK",
        "url": "https://www.niddk.nih.gov/health-information/endocrine-diseases",
    },
    {
        "category": "Hypothyroidism",
        "question": "What is hypothyroidism?",
        "keywords": "hypothyroidism underactive thyroid low hormone",
        "answer": (
            "Hypothyroidism occurs when the thyroid gland does not produce enough "
            "thyroid hormones. Possible symptoms can include tiredness, feeling cold, "
            "constipation and other changes. A healthcare professional can assess symptoms "
            "and arrange appropriate tests."
        ),
        "source": "NIDDK",
        "url": "https://www.niddk.nih.gov/health-information/endocrine-diseases/hypothyroidism",
    },
    {
        "category": "Hyperthyroidism",
        "question": "What is hyperthyroidism?",
        "keywords": "hyperthyroidism overactive thyroid high hormone",
        "answer": (
            "Hyperthyroidism occurs when the thyroid gland produces more thyroid hormones "
            "than the body needs. Possible symptoms may include a fast heartbeat, feeling "
            "hot, sweating, nervousness or sleep changes. A clinician can assess these symptoms."
        ),
        "source": "NIDDK",
        "url": "https://www.niddk.nih.gov/health-information/endocrine-diseases/hyperthyroidism",
    },
    {
        "category": "Symptoms",
        "question": "What are the symptoms of thyroid problems?",
        "keywords": "symptoms signs thyroid tiredness cold heat sweating constipation heartbeat",
        "answer": (
            "Thyroid-related symptoms vary. They may include tiredness, changes in temperature "
            "tolerance, constipation, sweating, changes in heartbeat, or changes in sleep. "
            "These symptoms can have causes other than thyroid conditions, so they do not "
            "confirm a diagnosis."
        ),
        "source": "NIDDK",
        "url": "https://www.niddk.nih.gov/health-information/endocrine-diseases",
    },
    {
        "category": "Causes",
        "question": "What causes thyroid problems?",
        "keywords": "causes reason thyroid autoimmune iodine inflammation genetics",
        "answer": (
            "Thyroid conditions can have different causes, including autoimmune conditions, "
            "thyroid inflammation and problems involving iodine. The cause depends on the "
            "specific thyroid condition and should be assessed by a healthcare professional."
        ),
        "source": "NIDDK",
        "url": "https://www.niddk.nih.gov/health-information/endocrine-diseases",
    },
    {
        "category": "TSH Test",
        "question": "What is TSH test?",
        "keywords": "tsh test thyroid stimulating hormone blood test",
        "answer": (
            "TSH stands for thyroid-stimulating hormone. A TSH blood test is commonly used "
            "to assess thyroid function. Results need to be interpreted by a healthcare "
            "professional, sometimes together with other thyroid tests."
        ),
        "source": "NIDDK",
        "url": "https://www.niddk.nih.gov/health-information/diagnostic-tests/thyroid-tests",
    },
    {
        "category": "T3 and T4",
        "question": "What are T3 and T4?",
        "keywords": "t3 t4 thyroid hormones blood test",
        "answer": (
            "T3 and T4 are thyroid hormones. Blood tests may measure these hormones along "
            "with TSH to help assess thyroid function. A clinician interprets the results "
            "in the context of the person's health."
        ),
        "source": "NIDDK",
        "url": "https://www.niddk.nih.gov/health-information/diagnostic-tests/thyroid-tests",
    },
    {
        "category": "Diet",
        "question": "What food is good for thyroid health?",
        "keywords": "diet food nutrition iodine healthy eating thyroid",
        "answer": (
            "A balanced diet supports general health. Iodine is important for thyroid "
            "hormone production, but too much iodine can also be harmful. Avoid starting "
            "supplements or making major diet changes to treat a thyroid condition without "
            "advice from a qualified healthcare professional."
        ),
        "source": "NIH",
        "url": "https://ods.od.nih.gov/factsheets/Iodine-HealthProfessional/",
    },
    {
        "category": "Lifestyle",
        "question": "How to maintain thyroid health?",
        "keywords": "lifestyle healthy habits sleep exercise thyroid health",
        "answer": (
            "General healthy habits include balanced nutrition, adequate sleep and regular "
            "physical activity. These habits support overall health but do not replace "
            "medical assessment or treatment for a thyroid condition."
        ),
        "source": "NHS",
        "url": "https://www.nhs.uk/conditions/thyroiditis/",
    },
    {
        "category": "Medication",
        "question": "Can I take thyroid medicine?",
        "keywords": "medicine medication tablet dosage prescription treatment",
        "answer": (
            "I cannot recommend medicines or dosages. Thyroid medicines should be used only "
            "as prescribed by a qualified healthcare professional. Do not start, stop or "
            "change prescribed medication based on chatbot advice."
        ),
        "source": "NIDDK",
        "url": "https://www.niddk.nih.gov/health-information/endocrine-diseases/hypothyroidism",
    },
    {
        "category": "Medical Help",
        "question": "When should I consult a doctor?",
        "keywords": "doctor consult medical help hospital specialist thyroid",
        "answer": (
            "Consult a qualified healthcare professional if you have persistent symptoms, "
            "a neck lump, questions about thyroid test results, or concerns about prescribed "
            "treatment. For severe or sudden symptoms, seek urgent medical help."
        ),
        "source": "NHS",
        "url": "https://www.nhs.uk/conditions/thyroiditis/",
    },
    {
        "category": "Thyroid Tests",
        "question": "How is thyroid tested?",
        "keywords": "thyroid diagnosis testing blood test tsh t3 t4",
        "answer": (
            "Thyroid function is commonly assessed through blood tests such as TSH and, "
            "when appropriate, T4 and T3. A healthcare professional decides which tests "
            "are suitable and explains the results."
        ),
        "source": "NIDDK",
        "url": "https://www.niddk.nih.gov/health-information/diagnostic-tests/thyroid-tests",
    },
]

df = pd.DataFrame(RECORDS)


def normalize_text(value):
    value = str(value).lower()
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    return " ".join(value.split())


def find_answer(question):
    q = normalize_text(question)

    if not q:
        return {
            "answer": "Please enter a question.",
            "source": "Help",
            "url": "https://www.niddk.nih.gov/",
        }

    emergency_words = [
        "chest pain", "difficulty breathing", "trouble breathing",
        "cannot breathe", "can't breathe", "unconscious", "seizure"
    ]
    if any(word in q for word in emergency_words):
        return {
            "answer": (
                "This may require urgent medical attention. Please contact local emergency "
                "services in India (112) or go to the nearest emergency department. "
                "Do not wait for a chatbot response."
            ),
            "source": "India Emergency Services",
            "url": "https://112.gov.in/",
        }

    medicine_words = [
        "medicine", "medication", "tablet", "dosage", "dose", "prescription"
    ]
    if any(word in q for word in medicine_words):
        return {
            "answer": (
                "I cannot recommend medicines or dosages. Please consult a qualified "
                "healthcare professional. Do not change prescribed medication based on "
                "chatbot advice."
            ),
            "source": "NIDDK",
            "url": "https://www.niddk.nih.gov/health-information/endocrine-diseases/hypothyroidism",
        }

    best_record = None
    best_score = 0.0

    for _, row in df.iterrows():
        question_score = SequenceMatcher(
            None, q, normalize_text(row["question"])
        ).ratio()
        keyword_score = SequenceMatcher(
            None, q, normalize_text(row["keywords"])
        ).ratio()
        category_score = SequenceMatcher(
            None, q, normalize_text(row["category"])
        ).ratio()

        words = set(q.split())
        keywords = set(normalize_text(row["keywords"]).split())
        overlap_score = len(words.intersection(keywords)) / max(1, len(words))

        final_score = max(
            question_score,
            keyword_score,
            category_score,
            overlap_score * 0.85,
        )

        if final_score > best_score:
            best_score = final_score
            best_record = row

    if best_record is not None and best_score >= 0.28:
        return {
            "answer": best_record["answer"],
            "source": best_record["source"],
            "url": best_record["url"],
        }

    return {
        "answer": (
            "Sorry, I could not find a suitable answer. You can ask about the thyroid "
            "gland, hypothyroidism, hyperthyroidism, symptoms, causes, TSH, T3, T4, "
            "diet or thyroid tests."
        ),
        "source": "NIDDK",
        "url": "https://www.niddk.nih.gov/health-information/endocrine-diseases",
    }


# Sidebar controls
st.sidebar.title("⚙️ Settings")
language = st.sidebar.radio("Language / மொழி", ["English", "தமிழ்"])
dark_mode = st.sidebar.toggle("Dark mode", value=False)

if st.sidebar.button("🗑️ Clear chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

# Theme
if dark_mode:
    st.markdown(
        """
        <style>
        .stApp {background-color:#101b2a;color:#ffffff;}
        p, label, li, .stMarkdown, .stText {color:#ffffff !important;}
        h1, h2, h3 {color:#bfe3ff !important;}
        [data-testid="stChatMessage"] {background-color:#1b2b3e;color:#ffffff;}
        </style>
        """,
        unsafe_allow_html=True,
    )

# Header and safety notice
if language == "தமிழ்":
    st.title("🩺 தைராய்டு சுகாதார உதவியாளர்")
    st.info(
        "கல்வி நோக்கத்திற்கான பொதுவான தகவல்கள் மட்டுமே. இந்த chatbot நோயைக் "
        "கண்டறியவோ மருந்து அல்லது அளவை பரிந்துரைக்கவோ முடியாது."
    )
    welcome = "வணக்கம்! தைராய்டு தொடர்பான பொதுவான கேள்விகளைக் கேளுங்கள்."
else:
    st.title("🩺 Thyroid Health Assistant")
    st.info(
        "Educational information only. This chatbot does not diagnose diseases "
        "or prescribe medicines or dosages."
    )
    welcome = (
        "Hello! Welcome to Thyroid Health Assistant. "
        "Ask your thyroid-related educational questions."
    )

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": welcome}]

# Quick questions
st.subheader("Quick Questions / விரைவு கேள்விகள்")
quick_questions = [
    "What is hypothyroidism?",
    "What is hyperthyroidism?",
    "What is TSH?",
    "What are thyroid symptoms?",
    "What is thyroid diet?",
    "When should I consult a doctor?",
]

columns = st.columns(2)
for index, question in enumerate(quick_questions):
    with columns[index % 2]:
        if st.button(question, key=f"quick_{index}", use_container_width=True):
            st.session_state.pending_question = question

# FAQ
with st.expander("Frequently Asked Questions"):
    for question in [
        "What is hypothyroidism?",
        "What is hyperthyroidism?",
        "What is TSH?",
        "What are T3 and T4?",
        "What causes thyroid problems?",
    ]:
        st.write("• " + question)

# Display chat history
st.subheader("Chat")
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Handle quick question or typed question
typed_question = st.chat_input(
    "Ask your thyroid question..." if language == "English"
    else "தைராய்டு கேள்வியை எழுதுங்கள்..."
)
question = typed_question or st.session_state.pop("pending_question", None)

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    result = find_answer(question)

    answer_text = (
        result["answer"]
        + f"\n\n**Source:** {result['source']}  "
        + f"\n[Read medical reference]({result['url']})"
    )
    st.session_state.messages.append(
        {"role": "assistant", "content": answer_text}
    )
    st.rerun()

st.caption(
    "Thyroid Health Assistant | Educational Purpose Only | "
    "Not a substitute for professional medical advice"
)

# Optional CSV export of the built-in educational FAQ dataset
with st.sidebar.expander("View FAQ dataset"):
    st.dataframe(df[["category", "question", "source"]], use_container_width=True)
    st.download_button(
        "Download FAQ dataset (CSV)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="thyroid_education_dataset.csv",
        mime="text/csv",
        use_container_width=True,
    )
