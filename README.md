#  CareerPilot AI

**An AI-powered conversational resume builder with smart, content-aware ATS scoring.**

> From a blank page to an ATS-ready resume, in one conversation.

Built by **Team Tech Innovators** for the **CODE-VITAL Hackathon (July 2026)**, AKS University.

---

##  Problem

Most beginners don't know what to write in a resume, how to describe their projects, or whether their resume will pass an ATS (Applicant Tracking System) scan.

##  Solution

CareerPilot AI works like a guided coach. You chat with it instead of filling in confusing forms. If an answer is too short, it asks follow-up questions and turns your reply into a strong, professional bullet point.

##  Features

- **Category-based flow:** choose *Student / Fresher* or *Working Professional* and get questions that fit you.
- **Conversational resume building:** share your details through a simple chat, and skip anything you don't want to answer.
- **Smart follow-up questions:** draws out real details about your projects and work.
- **AI-powered writing:** rewrites rough input and corrects spelling and grammar.
- **Content-aware ATS scoring:** checks quality and depth, not just filled fields.
- **Real-time feedback:** shows exactly why the score is low and what to improve.
- **Improvement loop:** "Fill Missing Details" re-asks only the missing or weak sections, then recalculates the score.
- **Live resume editor:** edit directly on the page, with 2 ATS-safe templates, 5 fonts, bold/italic, font size and heading colours.

##  How It Works

```mermaid
flowchart LR
    A[Choose category] --> B[Chat with AI]
    B --> C[Follow-up questions]
    C --> D[Resume generation]
    D --> E[ATS score and feedback]
    E --> F[Edit and improve]
```

##  Tech Stack

| Layer     | Technology                                                        |
|-----------|-------------------------------------------------------------------|
| Frontend  | HTML, CSS, JavaScript, Chart.js (score chart), Marked.js (Markdown to HTML) |
| Backend   | Python (Flask), Flask-CORS, REST APIs                             |
| AI Engine | Google Gemini API                                                 |
| Data      | In-memory session store on the server, browser `localStorage` for passing data between pages (no database yet) |

##  API Endpoints

| Endpoint             | Method | Purpose                                              |
|----------------------|--------|------------------------------------------------------|
| `/start-chat`        | POST   | Start the chat for a chosen category                 |
| `/chat-step`         | POST   | Send an answer and get the next question             |
| `/generate-followup` | POST   | Create follow-up questions for a weak project answer |
| `/followup-step`     | POST   | Collect follow-up answers and write the final bullet |
| `/generate-resume`   | POST   | Generate the resume from the collected data          |
| `/calculate-score`   | POST   | Calculate the ATS score and list what to improve     |
| `/start-refill`      | POST   | Start re-asking missing or weak fields               |
| `/refill-step`       | POST   | Collect the refilled answers                         |

##  Project Structure

```
.
├── app.py                # Flask backend: all APIs and Gemini calls
├── requirements.txt      # Python dependencies
├── .env                  # Your API key (never commit this file)
├── chat.html             # AI chat interface
├── resume-editor.html    # Live, editable resume
├── ats-score.html        # Animated ATS score and feedback
├── refill.html           # Re-ask missing or weak details
└── ...                   # Landing, login, category, PDF and thank-you pages
```

##  Getting Started

### Prerequisites

- Python 3 and pip
- A [Google Gemini API key](https://aistudio.google.com/apikey)
- [VS Code](https://code.visualstudio.com/) with the **Live Server** extension (or any static file server) to open the frontend pages

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/<your-username>/<your-repo>.git
   cd <your-repo>
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root:

   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

   > Keep this file private. It is listed in `.gitignore`, so it will not be pushed to GitHub.

### Run the app

The app runs as **two parts**, so keep both running.

**1. Start the backend** (runs on port **5001**):

```bash
python3 app.py
```

You should see `Running on http://127.0.0.1:5001`. Opening that address in a browser only shows a small JSON "backend is running" message; this is expected, because it is the API and not the website.

> Port 5001 is used because macOS reserves port 5000 for AirPlay Receiver.

**2. Open the frontend:**

In VS Code, right-click the landing page (`index.html`) and choose **Open with Live Server**. The app opens at `http://127.0.0.1:5500`.

##  Future Scope

- **AI Portfolio Generator:** create a shareable portfolio website from your resume data.
- **JD-Based Resume Building:** tailor a resume to a job description, or import an existing one to see its ATS score, strengths and gaps.
- **AI Mock Interview Coach:** generate interview questions from your resume and evaluate your answers.
- **Persistent storage:** add a database so users can save and return to their resumes.

##  Team: Tech Innovators

| Name           | Role                                                                                                                                                           | GitHub    |
|----------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------|
| Ayushi Gupta   | **Member 1, Team Leader:** Backend and AI (Flask APIs, Gemini chatbot and follow-up flow, ATS scoring), chat interface, live resume editor, ATS score dashboard | https://github.com/Ayushi2507-gif |
| Dhruv Tripathi | **Member 2:** Frontend (landing page, login/register, category selection)                                                                                      | https://github.com/dhruvtripathii102-cmd |
| Akash Pandey | **Member 3:** Project presentation and demo                                                                                                                    | https://github.com/Akash2007-git545 |

