# 🧠 CogniStream AI - Master Any Subject with Precision

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/framework-Flask-lightgrey.svg)](https://flask.palletsprojects.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Style: Tailwind](https://img.shields.io/badge/style-Tailwind_CSS-38B2AC.svg)](https://tailwindcss.com/)

**CogniStream AI** is a state-of-the-art educational platform that leverages High-Speed Hybrid Intelligence to democratize personalized learning. By combining the power of **Groq and Gemini models with LangGraph** with a premium user interface, we turn curiosity into expertise through structured roadmaps, curated resources, and interactive practice.

---

## ✨ Key Features

Sign-in is needed for courses, the AI assistant and resources.

- **🚀 AI Learning Lab**: a roadmap from beginner to advanced (0 to 100%), plus concepts, free resources and practice.
- **📚 21 courses**: tech and non-tech, including Salesforce, SAP, AWS, Generative AI, marketing, finance and HR, with free videos and reading.
- **📝 Tests**: AI-written multiple-choice questions per module and per course.
- **🎯 Skill Check**: answer open questions and get an AI-graded scorecard.
- **💬 AI Tutor**: a course chat that remembers the conversation.
- **📄 Resume Builder**: draft, review and fact-check, with PDF upload and export.
- **🔍 AI Logs**: every model call with time, tokens and quality scores at `/ai-logs`; optional Langfuse tracing.
- **🛡️ Security**: CSRF protection, sanitised AI output, security headers, login throttling and request limits.

---

## Screenshots

![Home page](docs/screenshots/home.png)

![Courses](docs/screenshots/courses.png)

![Course page](docs/screenshots/course.png)

### Original screens

#### 🏠 Home Page
<img width="1441" height="924" alt="Screenshot 2026-02-01 211306" src="https://github.com/user-attachments/assets/2e7f07cb-7dc8-432d-943b-9e930401a988" />
<img width="1446" height="726" alt="Screenshot 2026-02-01 211316" src="https://github.com/user-attachments/assets/c98ea3f9-103f-4db3-8140-cd126343aa8c" />



#### 📚 Course Explorer
<img width="1415" height="902" alt="Screenshot 2026-02-01 211332" src="https://github.com/user-attachments/assets/4f971208-f2fc-4081-a44f-447330e48da9" />
<img width="1408" height="792" alt="Screenshot 2026-02-01 211344" src="https://github.com/user-attachments/assets/f464d9f1-8afa-40e3-a0b6-04f6d5d46ebc" />

#### 🤖 AI Learning Lab
<img width="1481" height="689" alt="Screenshot 2026-02-01 211356" src="https://github.com/user-attachments/assets/141c4489-cde5-45d5-a3ae-9e6303920259" />
<img width="1373" height="838" alt="Screenshot 2026-02-01 211419" src="https://github.com/user-attachments/assets/7a8a49fb-c450-409f-a78f-669495bbb6bc" />

#### 👤 Resources
<img width="1456" height="924" alt="Screenshot 2026-02-01 211430" src="https://github.com/user-attachments/assets/382b752b-db59-4268-b2d0-c5cfce0a9ad9" />

#### 🎥 About
<img width="1448" height="924" alt="Screenshot 2026-02-01 211439" src="https://github.com/user-attachments/assets/fb7e9fee-26da-492c-b883-e139c0d16778" />

#### Contact
<img width="1414" height="927" alt="Screenshot 2026-02-01 211454" src="https://github.com/user-attachments/assets/4d6846d4-fd34-49f6-a2da-58e6f1ab49c4" />

---

## 🛠️ Tech Stack

- **Backend**: Python / Flask
- **AI Engine**: LangChain + LangGraph, Groq (gpt-oss-120b) with Gemini as backup and judge
- **Observability**: local call logs, LLM-as-judge scores, optional Langfuse tracing
- **Database**: SQLAlchemy (SQLite for development)
- **Frontend**: Tailwind CSS, Font Awesome, JavaScript (ES6+)
- **WSGI Server**: Gunicorn (Deployment-ready)

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- [Groq API Key](https://console.groq.com/)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Pragyan2004/CogniStream_AI.git
   cd CogniStream_AI
   ```

2. **Set up Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**
   Create a `.env` file in the root directory:
   ```env
   SECRET_KEY=your_super_secret_key
   GROQ_API_KEY=your_groq_api_key_here
   ```

5. **Run the Application**
   ```bash
   python app.py
   ```
   Visit `http://localhost:5000` in your browser.

Only if you change the classes used in the pages, rebuild the stylesheet (needs Node.js):
   ```bash
   npm install
   npm run build:css
   ```

![Roadmap](docs/screenshots/roadmap.png)

6. **Run the tests** (no API key needed)
   ```bash
   python -m unittest discover -s tests
   ```

7. **Score the tutor with the real models** (uses your API quota)
   ```bash
   python evals/run_evals.py
   ```

To send traces to Langfuse, add `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` and `LANGFUSE_BASE_URL` to `.env` (see `.env.example`). Prompts and answers are then stored there as well as sent to the model providers.

---

## 🌍 Deployment

CogniStream AI is ready for production using **Gunicorn**:

```bash
gunicorn app:app
```

The repository includes a `Procfile` for one-click deployment to platforms like Heroku or Render.

---

## 🤝 Community & Support

- **GitHub**: [Explore the code](https://github.com/Pragyan2004/CogniStream_AI)
- **Support**: Reach out at [support@cognistream.ai](mailto:support@cognistream.ai)

---

## 📜 License

Distributed under the MIT License. See [LICENSE](LICENSE) for more information.

---

*“The intelligence of a professor, the guidance of an advisor, and the resources of a library—all in one stream.”* - **CogniStream AI**
