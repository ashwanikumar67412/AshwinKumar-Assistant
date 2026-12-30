import os
import re
import datetime
from pathlib import Path

import requests
import pdfplumber
import streamlit as st


# =====================================================
# 1. BASIC CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Ashwin's CS Study Assistant",
    page_icon="🤖",
    layout="wide"
)

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "Data"

PDF_PATH = BASE_DIR / "comapanypolicys.pdf"
PDC_PATH = DATA_DIR / "pdc_knowledge.txt"


def load_env():
    env_file = BASE_DIR / ".env"

    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()

            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)

            if key.strip() not in os.environ:
                os.environ[key.strip()] = value.strip().strip('"').strip("'")


load_env()

try:
    API_KEY = st.secrets.get("GROQ_API_KEY") or os.getenv("GROQ_API_KEY", "")
    MODEL = st.secrets.get("GROQ_MODEL") or os.getenv(
        "GROQ_MODEL", "llama-3.1-8b-instant"
    )
except Exception:
    API_KEY = os.getenv("GROQ_API_KEY", "")
    MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")


# =====================================================
# 2. COMPUTER SCIENCE COURSE KNOWLEDGE
# =====================================================

COURSES = {

    "Programming Fundamentals": {
        "topics": [
            "Variables", "Data Types", "Operators",
            "Conditions", "Loops", "Functions",
            "Arrays", "Strings", "Recursion"
        ],
        "questions": [
            "What is programming?",
            "What is a variable?",
            "What are data types?",
            "What is a loop?",
            "Difference between for and while loop?",
            "What is a function?",
            "What is recursion?",
            "What is an array?"
        ]
    },

    "Object Oriented Programming": {
        "topics": [
            "Class", "Object", "Encapsulation",
            "Inheritance", "Polymorphism", "Abstraction",
            "Constructor", "Method Overloading"
        ],
        "questions": [
            "What is OOP?",
            "What is a class?",
            "What is an object?",
            "Explain inheritance.",
            "What is polymorphism?",
            "What is encapsulation?",
            "What is abstraction?",
            "What is a constructor?",
            "Difference between overloading and overriding?"
        ]
    },

    "Data Structures and Algorithms": {
        "topics": [
            "Array", "Linked List", "Stack", "Queue",
            "Circular Queue", "Priority Queue", "HashMap",
            "Tree", "BST", "AVL Tree", "Heap",
            "Searching", "Sorting", "Big O"
        ],
        "questions": [
            "What is a data structure?",
            "What is a stack?",
            "What is a queue?",
            "Explain FIFO and LIFO.",
            "What is a linked list?",
            "What is a circular queue?",
            "What is a priority queue?",
            "What is hashing?",
            "What is a HashMap?",
            "What is a binary search tree?",
            "What is an AVL tree?",
            "What is a heap?",
            "What is Big O notation?",
            "Difference between linear and binary search?",
            "Explain quicksort."
        ]
    },

    "Database Management Systems": {
        "topics": [
            "DBMS", "SQL", "MySQL", "Primary Key",
            "Foreign Key", "Normalization", "Joins",
            "Transactions", "ACID Properties"
        ],
        "questions": [
            "What is DBMS?",
            "What is a database?",
            "What is SQL?",
            "What is a primary key?",
            "What is a foreign key?",
            "What is normalization?",
            "Explain SQL joins.",
            "What are ACID properties?",
            "Difference between DELETE and TRUNCATE?",
            "What is a stored procedure?"
        ]
    },

    "Computer Networks and DCCN": {
        "topics": [
            "IP Address", "IPv4", "IPv6", "Subnetting",
            "VLAN", "DHCP", "DNS", "NAT", "TCP",
            "UDP", "Routing", "RIP", "OSPF", "BGP",
            "OSI Model", "ACL"
        ],
        "questions": [
            "What is computer networking?",
            "What is an IP address?",
            "What are IP address classes?",
            "What is CIDR?",
            "What is subnetting?",
            "What is VLAN?",
            "What is DHCP?",
            "What is DNS?",
            "What is NAT?",
            "Difference between TCP and UDP?",
            "What is static routing?",
            "What is RIP?",
            "What is OSPF?",
            "What is BGP?",
            "Explain the OSI model.",
            "What is an ACL?"
        ]
    },

    "Operating Systems": {
        "topics": [
            "Process", "Thread", "CPU Scheduling",
            "Deadlock", "Memory Management",
            "Paging", "Segmentation", "Synchronization",
            "Semaphore", "Mutex"
        ],
        "questions": [
            "What is an operating system?",
            "What is a process?",
            "What is a thread?",
            "Difference between process and thread?",
            "What is CPU scheduling?",
            "What is deadlock?",
            "What are the four conditions of deadlock?",
            "What is paging?",
            "What is virtual memory?",
            "What is a semaphore?",
            "What is a mutex?",
            "What is synchronization?"
        ]
    },

    "Software Engineering": {
        "topics": [
            "SDLC", "Waterfall Model", "Agile",
            "Scrum", "Requirements", "SRS",
            "Testing", "Maintenance", "UML"
        ],
        "questions": [
            "What is software engineering?",
            "What is SDLC?",
            "Explain the waterfall model.",
            "What is Agile methodology?",
            "What is Scrum?",
            "What is an SRS document?",
            "What is software testing?",
            "Difference between verification and validation?",
            "What is UML?",
            "What is software maintenance?"
        ]
    },

    "Artificial Intelligence": {
        "topics": [
            "AI", "Machine Learning", "Deep Learning",
            "Neural Networks", "NLP", "Computer Vision",
            "Supervised Learning", "Unsupervised Learning"
        ],
        "questions": [
            "What is Artificial Intelligence?",
            "What is machine learning?",
            "What is deep learning?",
            "Difference between AI and ML?",
            "What is a neural network?",
            "What is NLP?",
            "What is computer vision?",
            "What is supervised learning?",
            "What is unsupervised learning?",
            "What is generative AI?"
        ]
    },

    "Compiler Construction": {
        "topics": [
            "Compiler", "Lexical Analysis", "Parser",
            "Syntax Analysis", "Semantic Analysis",
            "Intermediate Code", "Code Optimization",
            "Code Generation", "Tokens", "Regular Expressions"
        ],
        "questions": [
            "What is a compiler?",
            "What is lexical analysis?",
            "What is a token?",
            "What is syntax analysis?",
            "What is semantic analysis?",
            "What is a parser?",
            "What is intermediate code?",
            "What is code optimization?",
            "Difference between compiler and interpreter?",
            "What is a symbol table?"
        ]
    },

    "Parallel and Distributed Computing": {
        "topics": [
            "Sequential Computing", "Concurrent Computing",
            "Parallel Computing", "Distributed Computing",
            "Moore's Law", "Race Condition",
            "Atomic Operation", "Critical Section",
            "Deadlock", "Synchronization",
            "Fault Tolerance", "Cloud Computing"
        ],
        "questions": [
            "What is sequential computing?",
            "What is concurrent computing?",
            "What is parallel computing?",
            "What is distributed computing?",
            "Difference between concurrency and parallelism?",
            "Difference between parallel and distributed computing?",
            "What is Moore's Law?",
            "What is synchronous communication?",
            "What is asynchronous communication?",
            "What is a race condition?",
            "What is an atomic operation?",
            "What is a critical section?",
            "What is mutual exclusion?",
            "What is deadlock?",
            "What is fault tolerance?",
            "What is cloud computing?",
            "What is concurrency control?"
        ]
    },

    "Cyber Security": {
        "topics": [
            "CIA Triad", "Encryption", "Decryption",
            "Authentication", "Authorization",
            "Firewall", "Malware", "Phishing",
            "Cryptography", "Network Security"
        ],
        "questions": [
            "What is cyber security?",
            "What is the CIA triad?",
            "What is encryption?",
            "What is decryption?",
            "What is authentication?",
            "Difference between authentication and authorization?",
            "What is a firewall?",
            "What is malware?",
            "What is phishing?",
            "What is cryptography?"
        ]
    },

    "Web Development": {
        "topics": [
            "HTML", "CSS", "JavaScript", "PHP",
            "Python", "Flask", "Laravel",
            "Frontend", "Backend", "API", "HTTP"
        ],
        "questions": [
            "What is web development?",
            "What is HTML?",
            "What is CSS?",
            "What is JavaScript?",
            "What is PHP?",
            "Difference between frontend and backend?",
            "What is an API?",
            "What is HTTP?",
            "What is Flask?",
            "What is Laravel?"
        ]
    },

    "Discrete Mathematics": {
        "topics": [
            "Set Theory", "Relations", "Functions",
            "Logic", "Propositions", "Graphs",
            "Trees", "Permutations", "Combinations"
        ],
        "questions": [
            "What is discrete mathematics?",
            "What is a set?",
            "What is a relation?",
            "What is a function?",
            "What is propositional logic?",
            "What is a truth table?",
            "What is a graph?",
            "What is a tree?",
            "What are permutations?",
            "What are combinations?"
        ]
    },

    "Computer Organization": {
        "topics": [
            "CPU", "ALU", "Registers", "Cache",
            "Memory", "Instruction Cycle",
            "Von Neumann Architecture", "Pipelining"
        ],
        "questions": [
            "What is computer organization?",
            "What is CPU?",
            "What is ALU?",
            "What are registers?",
            "What is cache memory?",
            "What is the instruction cycle?",
            "What is Von Neumann architecture?",
            "What is pipelining?"
        ]
    },

    "Human Computer Interaction": {
        "topics": [
            "HCI", "User Interface", "UX",
            "Usability", "Accessibility", "Prototyping"
        ],
        "questions": [
            "What is HCI?",
            "What is user interface?",
            "What is user experience?",
            "What is usability?",
            "What is accessibility?",
            "What is prototyping?"
        ]
    },

    "Information Systems": {
        "topics": [
            "Information System", "MIS", "TPS",
            "DSS", "Data", "Information"
        ],
        "questions": [
            "What is an information system?",
            "What is MIS?",
            "What is TPS?",
            "What is DSS?",
            "Difference between data and information?"
        ]
    }
}


# =====================================================
# 3. INSTANT ANSWERS
# =====================================================

QUICK_ANSWERS = {

    "parallel computing":
        "Parallel computing means multiple processors or CPU cores "
        "work at the same time to solve parts of a problem faster. "
        "Example: A GPU performing many calculations simultaneously.",

    "distributed computing":
        "Distributed computing uses multiple independent computers "
        "connected through a network to work together. Each computer "
        "has its own memory and communicates through message passing.",

    "sequential computing":
        "Sequential computing executes instructions one after another "
        "in a strict order using a single processing stream.",

    "concurrent computing":
        "Concurrent computing means multiple tasks make progress "
        "during overlapping periods of time. They do not necessarily "
        "execute at the exact same instant.",

    "race condition":
        "A race condition occurs when multiple processes access shared "
        "data and the result depends on the timing or order of operations.",

    "atomic operation":
        "An atomic operation is an indivisible operation that completes "
        "as one unit without interruption or interference.",

    "critical section":
        "A critical section is a part of a program that accesses shared "
        "resources and must be protected against simultaneous access.",

    "deadlock":
        "Deadlock occurs when two or more processes wait forever for "
        "resources held by each other.",

    "fault tolerance":
        "Fault tolerance is the ability of a system to continue operating "
        "even when some components fail.",

    "synchronous communication":
        "Synchronous communication requires the sender and receiver "
        "to coordinate or wait for each other. A phone call is an example.",

    "asynchronous communication":
        "Asynchronous communication allows a process to send a message "
        "and continue its work without waiting for an immediate reply. "
        "Email is an example.",

    "cloud computing":
        "Cloud computing provides computing resources such as servers, "
        "storage and processing over the internet.",

    "moore's law":
        "Moore's Law describes the historical trend that the number of "
        "transistors on a microchip approximately doubles every two years.",

    "stack":
        "A stack is a linear data structure that follows LIFO "
        "(Last In, First Out). Example: A stack of plates.",

    "queue":
        "A queue is a linear data structure that follows FIFO "
        "(First In, First Out). The first inserted element is removed first.",

    "linked list":
        "A linked list is a linear data structure consisting of nodes. "
        "Each node stores data and a reference to the next node.",

    "hashmap":
        "A HashMap stores data in key-value pairs and provides efficient "
        "average-case lookup, insertion and deletion.",

    "big o notation":
        "Big O notation describes how an algorithm's time or space "
        "requirements grow as input size increases.",

    "oop":
        "Object-Oriented Programming is a programming approach based "
        "on classes and objects. Its four main principles are "
        "encapsulation, inheritance, polymorphism and abstraction.",

    "inheritance":
        "Inheritance allows one class to acquire properties and methods "
        "from another class, supporting code reuse.",

    "polymorphism":
        "Polymorphism means one interface or method name can have "
        "different implementations depending on the object.",

    "encapsulation":
        "Encapsulation combines data and methods inside a class and "
        "controls access to the internal data.",

    "abstraction":
        "Abstraction hides unnecessary implementation details and "
        "shows only essential features.",

    "dbms":
        "DBMS stands for Database Management System. It is software "
        "used to create, store, manage and retrieve data.",

    "primary key":
        "A primary key uniquely identifies each record in a database table.",

    "foreign key":
        "A foreign key is a column that references a key in another "
        "table to establish a relationship.",

    "normalization":
        "Normalization organizes database tables to reduce data "
        "redundancy and improve data consistency.",

    "sql":
        "SQL stands for Structured Query Language. It is used to "
        "manage and retrieve data from relational databases.",

    "tcp":
        "TCP is a connection-oriented transport protocol that provides "
        "reliable and ordered data delivery.",

    "udp":
        "UDP is a connectionless transport protocol that sends data "
        "with low overhead but does not guarantee delivery.",

    "vlan":
        "A VLAN is a Virtual Local Area Network. It logically divides "
        "a physical network into separate broadcast domains.",

    "dhcp":
        "DHCP automatically assigns IP addresses and other network "
        "configuration details to devices.",

    "dns":
        "DNS translates domain names such as google.com into IP addresses.",

    "nat":
        "NAT translates IP addresses, commonly allowing private network "
        "devices to communicate with external networks.",

    "ip address":
        "An IP address is a logical numerical address used to identify "
        "a device on an IP network.",

    "operating system":
        "An operating system manages computer hardware and software "
        "resources and provides services to applications.",

    "process":
        "A process is a program currently being executed by the operating system.",

    "thread":
        "A thread is the smallest unit of execution within a process.",

    "cpu scheduling":
        "CPU scheduling selects which ready process or thread gets "
        "access to the CPU.",

    "compiler":
        "A compiler translates source code into another form, usually "
        "machine code or intermediate code.",

    "lexical analysis":
        "Lexical analysis is the compiler phase that converts source "
        "code characters into tokens.",

    "artificial intelligence":
        "Artificial Intelligence is the field of computing that develops "
        "systems capable of performing tasks that normally require human intelligence.",

    "machine learning":
        "Machine Learning is a branch of AI in which computers learn "
        "patterns from data to make predictions or decisions.",

    "deep learning":
        "Deep Learning is a type of machine learning that uses neural "
        "networks with multiple layers.",

    "cyber security":
        "Cyber security protects computers, networks and data from "
        "unauthorized access, attacks and damage.",

    "encryption":
        "Encryption converts readable information into an unreadable "
        "format to protect confidentiality.",

    "firewall":
        "A firewall monitors and controls incoming and outgoing "
        "network traffic based on security rules.",

    "html":
        "HTML stands for HyperText Markup Language. It structures "
        "content on web pages.",

    "css":
        "CSS stands for Cascading Style Sheets. It controls the "
        "appearance and layout of web pages.",

    "javascript":
        "JavaScript is a programming language commonly used to make "
        "web pages interactive.",

    "function":
        "A function is a reusable block of code designed to perform "
        "a particular task.",

    "array":
        "An array is a data structure that stores multiple elements "
        "of the same type in indexed positions.",

    "recursion":
        "Recursion is a programming technique in which a function "
        "calls itself until a base condition is reached.",

    "algorithm":
        "An algorithm is a finite sequence of well-defined steps "
        "used to solve a problem.",

    "computer network":
        "A computer network is a group of connected devices that "
        "communicate and share resources.",

    "osi model":
        "The OSI model has seven layers: Physical, Data Link, Network, "
        "Transport, Session, Presentation and Application.",

    "software engineering":
        "Software engineering applies systematic engineering principles "
        "to the design, development, testing and maintenance of software.",

    "sdlc":
        "SDLC stands for Software Development Life Cycle. Its common "
        "phases include planning, analysis, design, implementation, "
        "testing, deployment and maintenance.",

    "discrete mathematics":
        "Discrete Mathematics studies mathematical structures that "
        "are countable or distinct, including sets, logic, relations and graphs.",

    "computer organization":
        "Computer organization explains how hardware components such "
        "as the CPU, memory and input/output devices work together.",

    "hci":
        "Human Computer Interaction studies how people interact "
        "with computers and how to design usable interfaces."
}


# =====================================================
# 4. LOAD DOCUMENT KNOWLEDGE
# =====================================================

@st.cache_data(show_spinner=False)
def load_documents():

    documents = []

    if PDF_PATH.exists():
        try:
            with pdfplumber.open(PDF_PATH) as pdf:
                for page in pdf.pages:
                    content = page.extract_text() or ""

                    if content.strip():
                        documents.append(content)

        except Exception as error:
            print("PDF loading error:", error)

    if PDC_PATH.exists():
        content = PDC_PATH.read_text(encoding="utf-8")

        if content.strip():
            documents.append(content)

    return documents


DOCUMENTS = load_documents()


# =====================================================
# 5. SEARCH KNOWLEDGE
# =====================================================

def tokenize(text):
    return set(re.findall(r"[a-z0-9']+", text.lower()))


def get_context(question):

    query_words = tokenize(question)

    results = []

    # Search all built-in course topics and questions
    for course, details in COURSES.items():

        content = (
            course + " " +
            " ".join(details["topics"]) + " " +
            " ".join(details["questions"])
        )

        words = tokenize(content)

        score = len(query_words.intersection(words))

        if score:
            results.append((score, course + ": " + content))

    # Search uploaded documents
    for document in DOCUMENTS:

        paragraphs = [
            p.strip()
            for p in re.split(r"\n\s*\n", document)
            if p.strip()
        ]

        if not paragraphs:
            paragraphs = document.splitlines()

        for paragraph in paragraphs:

            words = tokenize(paragraph)

            score = len(query_words.intersection(words))

            if score:
                results.append((score, paragraph))

    results.sort(key=lambda x: x[0], reverse=True)

    return "\n\n".join(
        content for score, content in results[:7]
    )


# =====================================================
# 6. INSTANT ANSWER SYSTEM
# =====================================================

def instant_answer(question):

    q = question.lower().strip()

    q = re.sub(
        r"^(please )?(explain|define|what is|what are|tell me about|meaning of)\s+",
        "",
        q
    )

    q = re.sub(r"[^a-z0-9']+", " ", q).strip()

    q = re.sub(r"\s+", " ", q)

    # Match the longest relevant known concept
    matches = [
        term for term in QUICK_ANSWERS
        if re.search(r"\b" + re.escape(term) + r"\b", q)
    ]

    if matches:
        return QUICK_ANSWERS[max(matches, key=len)]

    return None


# =====================================================
# 7. GROQ AI SYSTEM
# =====================================================

def ask_groq(question, history):

    if not API_KEY:
        return (
            "Groq API key is missing. Please configure GROQ_API_KEY "
            "inside your .env file. Common definitions are still "
            "available through instant answers."
        )

    context = get_context(question)

    system_prompt = f"""
You are Ashwin Kumar's Complete Computer Science Study Assistant.

University: Iqra University
Degree: BS Computer Science
Coverage: All semesters

Your responsibilities:

1. Answer Computer Science questions accurately.
2. Explain concepts in simple English.
3. Give short answers when users ask simple questions.
4. Provide detailed explanations when users ask for details.
5. Include practical examples whenever useful.
6. Explain programming concepts with code examples when requested.
7. Help with university assignments and exam preparation.
8. Explain technical terms in beginner-friendly language.
9. Use the provided course information and documents.
10. Never invent official university policies or semester allocations.
11. If information is not available in the supplied material,
    clearly distinguish general knowledge from document content.

For simple questions, use 2-5 sentences.
For comparisons, use a table when useful.
For programming questions, provide understandable code.

CREATOR:
Ashwin Kumar

COURSE INFORMATION:
{str(COURSES)}

RETRIEVED DOCUMENT INFORMATION:
{context if context else "No directly matching document passage found."}
"""

    messages = [
        {"role": "system", "content": system_prompt}
    ]

    for message in history[-6:]:

        if message["role"] in ["user", "assistant"]:
            messages.append(message)

    messages.append({
        "role": "user",
        "content": question
    })

    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": 1000
    }

    try:

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=30
        )

        if response.status_code == 401:
            return "Invalid API key. Please check your Groq API key."

        if response.status_code == 429:
            return "API rate limit reached. Please try again later."

        response.raise_for_status()

        return response.json()["choices"][0]["message"]["content"].strip()

    except requests.exceptions.Timeout:

        return "The AI service is taking too long. Please try again."

    except requests.exceptions.RequestException:

        return "Unable to connect to Groq. Check your internet and API key."


# =====================================================
# 8. MAIN ANSWER FUNCTION
# =====================================================

def get_answer(question, history):

    q = question.lower()

    # NEW: greeting reply
    words = re.findall(r"[a-z]+", q)
    if words and all(word in ["hello", "hey", "hi"] for word in words):
        return "Hello! How can I help you?"

    if any(word in q for word in [
        "who created you",
        "who made you",
        "who developed you",
        "who built you"
    ]):
        return "I was created by Ashwin Kumar."

    # Instant answers first
    answer = instant_answer(question)

    if answer:
        return answer

    # Otherwise use Groq AI
    return ask_groq(question, history)


# =====================================================
# 9. STREAMLIT INTERFACE
# =====================================================

st.title("🤖 Ashwin's Assistant")

st.caption(
    "Iqra University | BS Computer Science "
)

st.markdown(
    "Welcome! Ask me Anything"
)


# Initialize conversation
if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Assalam-o-Alaikum! 👋\n\n"
                "I am Ashwin Kumar's Assistant. "
                "I can help you understand Computer Science "
                "subjects, prepare for exams and solve programming questions.\n\n"
                "Select a subject or ask me anything!"
            )
        }
    ]


# =====================================================
# 10. SIDEBAR - SUBJECT SELECTION
# =====================================================

with st.sidebar:

    st.title("📚 Study Dashboard")

    st.write("**Created by Ashwin Kumar**")

    st.divider()

    selected_course = st.selectbox(
        "Select Computer Science Subject",
        ["Choose a subject"] + list(COURSES.keys())
    )

    st.divider()

    st.subheader("Course Information")

    st.write("University: Iqra University")

    st.write("Program: BS Computer Science")

    st.write("Coverage: All Semesters")

    st.divider()

    st.subheader("Knowledge Sources")

    st.write("✓ Built-in CS course knowledge")

    st.write("✓ Parallel Computing notes")

    st.write("✓ Company Policy PDF")

    st.caption("AI Model: " + MODEL)


# =====================================================
# 11. SUBJECT QUESTIONS
# =====================================================

if selected_course != "Choose a subject":

    st.subheader("📖 " + selected_course)

    st.write("**Important Topics:**")

    st.write(", ".join(COURSES[selected_course]["topics"]))

    st.write("**Practice Questions:**")

    questions = COURSES[selected_course]["questions"]

    columns = st.columns(2)

    for index, question in enumerate(questions):

        if columns[index % 2].button(
            question,
            key=f"question_{selected_course}_{index}",
            use_container_width=True
        ):

            st.session_state.pending_question = question
            st.rerun()


# =====================================================
# 12. CHAT HISTORY DISPLAY
# =====================================================

st.divider()

st.subheader("💬 Chat with Ashwin's Assistant")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# =====================================================
# 13. CHAT INPUT
# =====================================================

user_input = st.chat_input(
    "Ask your Computer Science question..."
)

if st.session_state.get("pending_question"):

    user_input = st.session_state.pop("pending_question")


if user_input:

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):

        with st.spinner("Preparing your answer..."):

            answer = get_answer(
                user_input,
                st.session_state.messages[:-1]
            )

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


# =====================================================
# 14. FOOTER
# =====================================================

st.divider()

st.caption(
    "Ashwin Kumar | BS Computer Science Study Assistant | "
    "Powered by Streamlit and Groq AI"
)

# =====================================================
# 3.1 ADDITIONAL INSTANT QUESTIONS AND ANSWERS
# =====================================================

ADDITIONAL_ANSWERS = {

    # PROGRAMMING FUNDAMENTALS
    "programming": "Programming is the process of writing instructions that tell a computer how to perform specific tasks.",
    "variable": "A variable is a named memory location used to store data. Example: age = 20.",
    "data types": "Data types define the kind of value a variable can store, such as integer, float, string and boolean.",
    "loop": "A loop repeatedly executes a block of code while a condition is satisfied or for a specified number of iterations.",
    "for loop": "A for loop repeats code for a known sequence or number of iterations.",
    "while loop": "A while loop repeatedly executes code as long as its condition remains true.",
    "difference between for and while loop": "A for loop is commonly used when the number of iterations is known. A while loop is useful when repetition depends on a condition.",
    "string": "A string is a sequence of characters used to represent text, such as 'Hello World'.",
    "operators": "Operators are symbols used to perform operations on values, such as addition (+), subtraction (-), multiplication (*) and comparison (==).",

    # OBJECT ORIENTED PROGRAMMING
    "class": "A class is a blueprint or template used to create objects. It defines their attributes and methods.",
    "object": "An object is an instance of a class containing data and methods.",
    "constructor": "A constructor is a special method called when an object is created. It initializes the object's data.",
    "method overloading": "Method overloading means defining multiple methods with the same name but different parameter lists in the same class.",
    "method overriding": "Method overriding occurs when a child class provides its own implementation of a method inherited from its parent class.",
    "overloading and overriding": "Overloading uses the same method name with different parameters. Overriding changes an inherited method's implementation in a child class.",
    "four pillars of oop": "The four pillars of OOP are encapsulation, inheritance, polymorphism and abstraction.",

    # DATA STRUCTURES AND ALGORITHMS
    "lifo": "LIFO means Last In, First Out. The last element inserted is the first one removed. A stack follows LIFO.",
    "fifo": "FIFO means First In, First Out. The first element inserted is the first one removed. A queue follows FIFO.",
    "stack": "A stack is a linear data structure that follows LIFO. Its main operations are push, pop and peek.",
    "queue": "A queue is a linear data structure that follows FIFO. Its main operations are enqueue and dequeue.",
    "circular queue": "A circular queue connects its last position back to its first position to reuse empty spaces efficiently.",
    "priority queue": "A priority queue removes elements according to their priority instead of simply following insertion order.",
    "binary search": "Binary search finds an element in a sorted collection by repeatedly dividing the search interval into half. Its time complexity is O(log n).",
    "linear search": "Linear search checks elements one by one until the required element is found. Its time complexity is O(n).",
    "bubble sort": "Bubble sort repeatedly compares adjacent elements and swaps them if they are in the wrong order. Its average and worst-case time complexity is O(n²).",
    "insertion sort": "Insertion sort builds a sorted section by inserting each new element into its correct position. Its worst-case time complexity is O(n²).",
    "selection sort": "Selection sort repeatedly selects the smallest element from the unsorted section and places it in the correct position. Its time complexity is O(n²).",
    "quick sort": "Quick sort selects a pivot, partitions elements around it and recursively sorts the partitions. Its average time complexity is O(n log n).",
    "radix sort": "Radix sort sorts numbers digit by digit, processing digits from least significant to most significant or vice versa.",
    "hashing": "Hashing converts a key into an index using a hash function. It helps provide fast data insertion and searching.",
    "binary search tree": "A Binary Search Tree is a tree where values smaller than a node are stored on the left and larger values on the right.",
    "avl tree": "An AVL tree is a self-balancing binary search tree in which the height difference between left and right subtrees is at most one.",
    "heap": "A heap is a complete binary tree that follows the heap property. A max heap has the largest value at the root, while a min heap has the smallest.",
    "time complexity": "Time complexity describes how the execution time of an algorithm grows as the input size increases.",
    "space complexity": "Space complexity measures how much additional memory an algorithm requires as input size increases.",

    # DATABASE MANAGEMENT SYSTEMS
    "database": "A database is an organized collection of data that can be stored, accessed, managed and updated.",
    "delete and truncate": "DELETE removes selected rows and can use a WHERE condition. TRUNCATE removes all rows from a table, generally without deleting the table structure.",
    "sql joins": "SQL joins combine records from two or more tables using related columns. Common types are INNER JOIN, LEFT JOIN, RIGHT JOIN and FULL OUTER JOIN.",
    "inner join": "INNER JOIN returns only records that have matching values in both tables.",
    "left join": "LEFT JOIN returns all records from the left table and matching records from the right table.",
    "acid properties": "ACID stands for Atomicity, Consistency, Isolation and Durability. These properties help ensure reliable database transactions.",
    "stored procedure": "A stored procedure is a reusable collection of SQL statements stored inside a database.",
    "transaction": "A database transaction is a sequence of operations treated as one logical unit of work.",

    # COMPUTER NETWORKS
    "ipv4": "IPv4 is a 32-bit addressing system written in four decimal octets, such as 192.168.1.1.",
    "ipv6": "IPv6 is a 128-bit addressing system developed to provide a much larger address space than IPv4.",
    "cidr": "CIDR stands for Classless Inter-Domain Routing. It represents an IP network using a prefix length, such as 192.168.1.0/24.",
    "subnetting": "Subnetting divides a large IP network into smaller logical networks to improve address management and network organization.",
    "osi model": "The seven OSI layers are Physical, Data Link, Network, Transport, Session, Presentation and Application.",
    "tcp and udp": "TCP provides reliable, connection-oriented communication. UDP provides connectionless communication with lower overhead but no delivery guarantee.",
    "rip": "RIP stands for Routing Information Protocol. It is a distance-vector routing protocol that uses hop count as its routing metric.",
    "rip version 2": "RIPv2 is a classless distance-vector routing protocol that supports VLSM and CIDR and uses multicast address 224.0.0.9.",
    "ospf": "OSPF stands for Open Shortest Path First. It is a link-state routing protocol that uses the shortest path first algorithm.",
    "bgp": "BGP stands for Border Gateway Protocol. It exchanges routing information between autonomous systems on the internet.",
    "acl": "An Access Control List is a set of rules used to permit or deny network traffic.",
    "static routing": "Static routing is a method in which network routes are manually configured by a network administrator.",
    "arp": "ARP stands for Address Resolution Protocol. It finds the MAC address associated with an IPv4 address on a local network.",

    # OPERATING SYSTEMS
    "process and thread": "A process is an independent running program with its own memory space. A thread is a smaller execution unit within a process that shares its resources.",
    "cpu scheduling": "CPU scheduling decides which ready process gets CPU time. Common algorithms include FCFS, SJF, Priority Scheduling and Round Robin.",
    "round robin": "Round Robin is a CPU scheduling algorithm that gives each process a fixed time slice called a time quantum.",
    "deadlock conditions": "The four necessary deadlock conditions are mutual exclusion, hold and wait, no preemption and circular wait.",
    "paging": "Paging divides virtual memory into fixed-size pages and physical memory into fixed-size frames.",
    "virtual memory": "Virtual memory allows a computer to use secondary storage as an extension of RAM, enabling programs to use more memory than physically available.",
    "semaphore": "A semaphore is a synchronization mechanism used to control access to shared resources using counters and wait/signal operations.",
    "mutex": "A mutex is a locking mechanism that allows only one thread at a time to access a protected critical section.",

    # SOFTWARE ENGINEERING
    "waterfall model": "The Waterfall model is a sequential software development approach in which phases such as requirements, design, implementation and testing follow one another.",
    "agile": "Agile is an iterative software development approach that emphasizes flexibility, collaboration, continuous feedback and frequent delivery.",
    "scrum": "Scrum is an Agile framework that organizes development into short iterations called sprints.",
    "srs": "SRS stands for Software Requirements Specification. It documents the functional and non-functional requirements of a software system.",
    "verification and validation": "Verification checks whether the product is being built correctly according to specifications. Validation checks whether the correct product is being built for user needs.",
    "software testing": "Software testing evaluates an application to identify defects and verify that it meets requirements.",

    # ARTIFICIAL INTELLIGENCE
    "neural network": "A neural network is a machine learning model inspired by the human brain. It consists of interconnected artificial neurons organized into layers.",
    "nlp": "Natural Language Processing enables computers to understand, interpret and generate human language.",
    "computer vision": "Computer vision enables computers to analyze and understand images and videos.",
    "supervised learning": "Supervised learning trains a model using labeled data containing inputs and their correct outputs.",
    "unsupervised learning": "Unsupervised learning finds patterns or groups in data without predefined labels.",
    "generative ai": "Generative AI creates new content such as text, images, audio and code based on patterns learned from training data.",

    # COMPILER CONSTRUCTION
    "token": "A token is the smallest meaningful unit recognized by a compiler, such as a keyword, identifier, operator or number.",
    "syntax analysis": "Syntax analysis checks whether tokens follow the grammar rules of a programming language and usually builds a parse tree.",
    "semantic analysis": "Semantic analysis checks the meaning of source code, including type compatibility, declarations and scope rules.",
    "symbol table": "A symbol table stores information about identifiers, such as variable names, data types, scope and memory locations.",
    "compiler and interpreter": "A compiler translates source code before execution, while an interpreter executes instructions through an interpretation process.",

    # CYBER SECURITY
    "cia triad": "The CIA triad consists of Confidentiality, Integrity and Availability. These are three fundamental goals of information security.",
    "authentication": "Authentication verifies the identity of a user or system.",
    "authorization": "Authorization determines what an authenticated user is allowed to access or perform.",
    "phishing": "Phishing is a cyberattack in which attackers use deceptive messages or websites to steal sensitive information.",
    "malware": "Malware is malicious software designed to damage systems, steal information or gain unauthorized access.",
    "decryption": "Decryption converts encrypted information back into its original readable form.",

    # WEB DEVELOPMENT
    "frontend": "Frontend development focuses on the visual and interactive parts of a website that users see and interact with.",
    "backend": "Backend development manages server-side logic, databases, authentication and application functionality.",
    "api": "An API is an Application Programming Interface that allows different software systems to communicate.",
    "http": "HTTP stands for HyperText Transfer Protocol. It is used for communication between web browsers and web servers.",
    "flask": "Flask is a lightweight Python web framework used to build web applications and APIs.",
    "php": "PHP is a server-side scripting language commonly used for dynamic websites and web applications.",

    # DISCRETE MATHEMATICS
    "set": "A set is a well-defined collection of distinct objects or elements.",
    "relation": "A relation is a connection between elements of two sets, represented as a set of ordered pairs.",
    "function": "A mathematical function assigns exactly one output to each input in its domain.",
    "propositional logic": "Propositional logic studies statements that can be either true or false and how they combine using logical operators.",
    "truth table": "A truth table displays the truth values of a logical expression for all possible combinations of its inputs.",
    "permutations": "A permutation is an arrangement of objects where order matters.",
    "combinations": "A combination is a selection of objects where order does not matter.",

    # COMPUTER ORGANIZATION
    "cpu": "CPU stands for Central Processing Unit. It executes instructions and controls the operations of a computer.",
    "alu": "ALU stands for Arithmetic Logic Unit. It performs arithmetic calculations and logical operations.",
    "registers": "Registers are small, high-speed storage locations inside the CPU used to hold data and instructions temporarily.",
    "cache memory": "Cache memory is small, fast memory that stores frequently used data to reduce CPU access time.",
    "von neumann architecture": "Von Neumann architecture is a computer design in which instructions and data are stored in the same memory.",
    "What is pipelining": "Pipelining improves processor performance by overlapping different stages of instruction execution.",

    # HUMAN COMPUTER INTERACTION
    "user interface": "A User Interface is the part of a system through which users interact with software or hardware.",
    "user experience": "User Experience describes the overall experience a person has when interacting with a product or system.",
    "usability": "Usability measures how easily and effectively users can interact with a system.",
    "accessibility": "Accessibility means designing systems so people with different abilities can use them.",

    # INFORMATION SYSTEMS
    "mis": "MIS stands for Management Information System. It provides information to support management planning and decision-making.",
    "tps": "TPS stands for Transaction Processing System. It records and processes routine business transactions.",
    "dss": "DSS stands for Decision Support System. It helps managers make decisions using data and analytical models.",
    "data and information": "Data consists of raw facts. Information is processed and organized data that has meaning and supports decision-making."
}


# Add the additional answers to your existing answer dictionary.
QUICK_ANSWERS.update(ADDITIONAL_ANSWERS)

# =====================================================
# 2.1 EXTRA PRACTICE QUESTIONS
# =====================================================

EXTRA_QUESTIONS = {
    "Programming Fundamentals": [
        "Explain the difference between compiler and interpreter.",
        "What is the difference between local and global variables?",
        "What are logical and relational operators?",
        "What is an infinite loop?",
        "What is the difference between an array and a string?"
    ],

    "Object Oriented Programming": [
        "What are the four pillars of OOP?",
        "What is constructor overloading?",
        "What is the difference between an abstract class and interface?",
        "What is the super keyword in Java?",
        "What is runtime polymorphism?"
    ],

    "Data Structures and Algorithms": [
        "What is LIFO?",
        "What is FIFO?",
        "Explain circular queue with an example.",
        "What is the difference between stack and queue?",
        "What is the difference between min heap and max heap?",
        "What is the time complexity of binary search?",
        "Explain bubble sort.",
        "What is the difference between quicksort and radix sort?",
        "What is collision in hashing?",
        "What is linear probing?"
    ],

    "Database Management Systems": [
        "What is a database transaction?",
        "Explain the four ACID properties.",
        "What is an INNER JOIN?",
        "What is a LEFT JOIN?",
        "What is the difference between DELETE and TRUNCATE?",
        "What is a database schema?",
        "What is referential integrity?"
    ],

    "Computer Networks and DCCN": [
        "What is IPv4?",
        "What is IPv6?",
        "Explain the seven layers of the OSI model.",
        "What is the difference between TCP and UDP?",
        "What is ARP?",
        "What is RIPv2?",
        "What is VLSM?",
        "What is the difference between RIP and OSPF?",
        "What is BGP?",
        "What is router-on-a-stick?"
    ],

    "Operating Systems": [
        "What are the four conditions of deadlock?",
        "What is Round Robin scheduling?",
        "What is the difference between paging and segmentation?",
        "What is virtual memory?",
        "What is a mutex?",
        "What is a semaphore?",
        "What is starvation in operating systems?"
    ],

    "Software Engineering": [
        "What are the phases of SDLC?",
        "What is the difference between Agile and Waterfall?",
        "What is functional testing?",
        "What is non-functional testing?",
        "What is black-box testing?",
        "What is white-box testing?",
        "What is software maintenance?"
    ],

    "Artificial Intelligence": [
        "What is a neural network?",
        "What is Natural Language Processing?",
        "What is computer vision?",
        "What is the difference between supervised and unsupervised learning?",
        "What is reinforcement learning?",
        "What are large language models?"
    ],

    "Compiler Construction": [
        "What is a token?",
        "What is a lexeme?",
        "What is syntax analysis?",
        "What is semantic analysis?",
        "What is a parse tree?",
        "What is a symbol table?",
        "What is code optimization?"
    ],

    "Parallel and Distributed Computing": [
        "What is parallel processing?",
        "What is concurrency?",
        "What is message passing?",
        "What is shared memory?",
        "What is distributed memory?",
        "What is synchronization?",
        "What is mutual exclusion?",
        "What is fault tolerance?"
    ],

    "Cyber Security": [
        "Explain the CIA triad.",
        "What is authentication?",
        "What is authorization?",
        "What is encryption and decryption?",
        "What is phishing?",
        "What is malware?",
        "What is a firewall?"
    ],

    "Web Development": [
        "What is the difference between frontend and backend?",
        "What is an API?",
        "What is HTTP?",
        "What is the difference between HTML and CSS?",
        "What is JavaScript used for?",
        "What is Flask?",
        "What is PHP?"
    ],

    "Discrete Mathematics": [
        "What is propositional logic?",
        "What is a truth table?",
        "What is a mathematical relation?",
        "What is a permutation?",
        "What is a combination?",
        "What is graph theory?"
    ],

    "Computer Organization": [
        "What is the function of ALU?",
        "What are CPU registers?",
        "What is cache memory?",
        "Explain Von Neumann architecture."
    ],

    "Human Computer Interaction": [
        "What is usability?",
        "What is user experience?",
        "What is accessibility?",
        "What is user interface design?",
        "What is prototyping?"
    ],

    "Information Systems": [
        "What is MIS?",
        "What is TPS?",
        "What is DSS?",
        "What is the difference between data and information?",
        "How do information systems support decision-making?"
    ]
}

for course_name, extra in EXTRA_QUESTIONS.items():
    COURSES[course_name]["questions"].extend(extra)

def instant_answer(question):

    q = question.lower().strip()
    q = re.sub(r"[^a-z0-9']+", " ", q)
    q = re.sub(r"\s+", " ", q).strip()

    # Remove common question phrases
    prefixes = [
        "please explain ",
        "can you explain ",
        "explain ",
        "define ",
        "what is ",
        "what are ",
        "tell me about ",
        "meaning of ",
        "can you tell me about "
    ]

    for prefix in prefixes:
        if q.startswith(prefix):
            q = q[len(prefix):].strip()
            break

    q = re.sub(r"\s+(in simple words|with example|with an example)$", "", q)
    q = q.strip(" ?.")

    # Exact matching first
    if q in QUICK_ANSWERS:
        return QUICK_ANSWERS[q]

    # Match known concepts
    matches = [
        term for term in QUICK_ANSWERS
        if re.search(r"\b" + re.escape(term) + r"\b", q)
    ]

    if matches:
        return QUICK_ANSWERS[max(matches, key=len)]

    return None
