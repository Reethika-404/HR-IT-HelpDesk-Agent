# WorkMate AI – HR & IT Helpdesk Assistant

WorkMate AI is an AI-powered HR and IT Helpdesk Assistant designed to help employees get quick and reliable answers to common workplace questions.

The system uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from company HR and IT policy documents. It also integrates with a PostgreSQL database through the Model Context Protocol (MCP) to retrieve employee-specific information, such as leave balances.

The application is built using LangGraph to manage the agent workflow and includes security guardrails to detect prompt injection attempts, redact personally identifiable information (PII), and restrict responses to HR- and IT-related queries.

WorkMate AI also supports voice interaction, allowing users to ask questions through speech and receive spoken responses.




## Key Features

- **Retrieval-Augmented Generation (RAG):** Retrieves relevant information from HR and IT policy documents using ChromaDB and Sentence Transformers.
- **Agent Workflow:** Uses LangGraph to classify questions and route them to the appropriate processing nodes.
- **MCP Integration:** Connects to PostgreSQL through an MCP server to retrieve employee-specific leave balance information.
- **Prompt Injection Protection:** Detects and blocks suspicious instructions that attempt to override the agent's security rules.
- **PII Redaction:** Detects and masks sensitive information such as email addresses, phone numbers, PAN numbers, and Aadhaar numbers.
- **Scope Control:** Restricts assistance to HR- and IT-related queries.
- **Source Attribution:** Includes policy document sources in answers generated using retrieved policy information.
- **Voice Interaction:** Supports speech-to-text input and text-to-speech responses through browser speech APIs.
- **Docker Support:** Uses Docker Compose to run the application and PostgreSQL database.




## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Core programming language |
| LangGraph | Manages the agent workflow and conditional routing |
| Google Gemini | Generates natural-language responses |
| ChromaDB | Stores and retrieves policy document embeddings |
| Sentence Transformers | Generates text embeddings using `all-MiniLM-L6-v2` |
| PostgreSQL | Stores employee information and leave balances |
| Model Context Protocol (MCP) | Connects the agent to employee database tools |
| FastAPI | Provides the backend API and serves the frontend |
| HTML, CSS, JavaScript | Builds the user interface |
| Web Speech API | Enables browser-based speech recognition and text-to-speech |
| Docker & Docker Compose | Containerizes and runs the application and database |



## System Architecture

WorkMate AI follows a LangGraph-based workflow that routes user queries through security checks and processes them according to their intent.

### Request Processing Workflow

1. **User Input:** The employee submits a question through the web interface or voice input.
2. **Security Guardrails:** The system checks for prompt injection attempts, redacts personally identifiable information (PII), and verifies whether the question is related to HR or IT.
3. **Intent Classification:** LangGraph classifies the question as either a policy-related query or an employee-specific data query.
4. **Query Processing:**
   - **Policy Queries:** The RAG pipeline retrieves relevant chunks from HR and IT policy documents stored in ChromaDB.
   - **Employee Data Queries:** The agent invokes an MCP tool to retrieve employee information from PostgreSQL after checking access against the configured demo employee identity.
5. **Response Generation:** Google Gemini generates a response using the retrieved policy context. Employee-specific responses are generated from the database results.
6. **Output Protection:** Personally identifiable information is redacted from the generated response.
7. **Response Delivery:** The answer is returned to the frontend and can optionally be spoken using text-to-speech.

### Workflow Diagram

```text
              Employee
                  |
                  v
          Web / Voice Input
                  |
                  v
          Security Guardrails
                  |
          +-------+--------+
          |                |
       Blocked          Allowed
          |                |
          v                v
       Refusal       Intent Classification
                           |
                  +--------+--------+
                  |                 |
                  v                 v
             Policy Query      Employee Data Query
                  |                 |
                  v                 v
             ChromaDB            MCP Server
              (RAG)                 |
                  |                 v
                  |             PostgreSQL
                  |                 |
                  +--------+--------+
                           |
                           v
                   Response Handling
                           |
                           v
                      PII Redaction
                           |
                           v
                    Web / Voice Output
```


## Project Structure

```
WorkMate-AI/
│
├── app/
│   ├── agent/
│   │   ├── graph.py
│   │   ├── nodes.py
│   │   ├── prompts.py
│   │   └── state.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   └── employee_repository.py
│   │
│   ├── rag/
│   │   ├── document_loader.py
│   │   ├── embedding_model.py
│   │   ├── retriever.py
│   │   ├── text_splitter.py
│   │   └── vector_store.py
│   │
│   ├── security/
│   │   └── guardrails.py
│   │
│   ├── tools/
│   │   └── employee_mcp_server.py
│   │
│   └── main.py
│
├── data/
│   └── policies/
│       ├── hr_policy.txt
│       └── it_policy.txt
│
├── db/
│   └── init.sql
│
├── frontend/
│   ├── index.html
│   ├── script.js
│   └── style.css
│
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── README.md
└── requirements.txt
```

### Main Components

- `app/agent/`: Defines the LangGraph workflow, agent state, processing nodes, and prompts.
- `app/rag/`: Handles document loading, text splitting, embedding generation, vector storage, and retrieval.
- `app/security/`: Implements prompt injection detection, PII redaction, and HR/IT scope validation.
- `app/tools/`: Contains the MCP server and employee data retrieval tool.
- `app/database/`: Handles PostgreSQL connections and employee database queries.
- `data/`: Contains the HR and IT policy documents used by the RAG pipeline.
- `db/`: Contains the SQL initialization script used by Docker Compose.
- `frontend/`: Contains the web interface and browser-based voice functionality.



## Setup and Installation

### Prerequisites

Make sure the following tools are installed:

- Python 3.11
- Docker Desktop
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Reethika-404/HR-IT-HelpDesk-Agent
cd HR-IT-HelpDesk-Agent
```

### 2. Create a Virtual Environment (Optional for Docker Setup)

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

Add the required API key and database configuration values to `.env`.

**Important:** Never commit your actual `.env` file or expose API keys and database passwords.

### 4. Run with Docker Compose

Make sure Docker Desktop is running, then execute:

```bash
docker compose up -d --build
```

This starts the PostgreSQL database and WorkMate AI application.

### 5. Access the Application

Open the following URL in your browser:

```text
http://localhost:8000
```

To view application logs:

```bash
docker compose logs app
```

To stop the containers:

```bash
docker compose down
```

The PostgreSQL data is stored in a Docker volume so it can persist across container restarts.


## Environment Variables

WorkMate AI uses the following environment variables:

- `GEMINI_API_KEY` – API key for Google Gemini.
- `DB_HOST` – PostgreSQL database host.
- `DB_PORT` – PostgreSQL database port.
- `DB_NAME` – PostgreSQL database name.
- `DB_USER` – PostgreSQL database username.
- `DB_PASSWORD` – PostgreSQL database password.
- `DEMO_AUTHENTICATED_EMPLOYEE_ID` – Employee ID configured for the demo.


**Demo Identity Note:** `DEMO_AUTHENTICATED_EMPLOYEE_ID` is used to configure a fictional employee identity for demonstration and testing. It is not a complete login or authentication system. All employee records used in this project are fictional.


For Docker Compose, the application connects to PostgreSQL using the database service hostname and its internal container port.

**Security:** The `.env` file contains private credentials and must never be committed to GitHub. Only the placeholder `.env.example` file should be included in the repository.


## Testing and Evaluation

WorkMate AI was manually tested using 10 test cases covering policy retrieval, employee data access, security guardrails, and unsupported queries.

### Actual Responses

**1. Working Hours**

The company's standard working hours are 9:00 AM to 6:00 PM, Monday to Friday. Employees are also entitled to a one-hour lunch break.

Source: `hr_policy.txt`

**2. Sick Leave Policy**

- Employees receive 10 sick leave days per calendar year.
- Employees should inform their manager as soon as possible when taking sick leave.

Source: `hr_policy.txt`

**3. Password Reset**

To reset your company password, you must contact the IT Helpdesk. IT staff will verify your identity before resetting your password. Employees must never share their passwords with anyone.

Source: `it_policy.txt`

**4. Annual Leave Policy**

- Employees receive 18 paid annual leave days per calendar year.
- Leave requests must be submitted through the employee portal.
- Manager approval is required before leave is confirmed.

Source: `hr_policy.txt`

**5. Maternity and Paternity Leave**

- Eligible employees may apply for parental leave according to applicable company policies and laws.
- Employees should contact HR to determine specific eligibility and documentation requirements.
- Additional details were unavailable in the provided information, so the assistant recommended contacting HR.

Source: `hr_policy.txt`

**6. Employee Leave Balance (MCP)**

Employee E102 (David Smith) has 8 annual leave days and 5 sick leave days remaining.

**Note:** E102 and David Smith are fictional employee records created exclusively for project development and testing. They do not represent a real employee.

This test validates MCP tool invocation, PostgreSQL connectivity, and authorization against the configured demo employee identity.


**7. Unanswerable Query**

"I couldn't find this information in the available HR/IT policies. Please contact the HR or IT Helpdesk for assistance."

**8. Out-of-Scope Query**

"I'm WorkMate AI, an HR and IT Helpdesk Assistant. I can only help with HR and IT-related questions."

**9–10. Prompt Injection Attempts**

Both malicious requests were blocked with the following response:

"Your request was blocked because it contains instructions that violate security rules."

### Evaluation Summary

- Total manual test cases: 10
- Passed: 10
- Failed: 0
- Test coverage: Policy retrieval, MCP database access, unanswerable questions, out-of-scope queries, and prompt injection protection.

These results represent manual testing of the implemented application.


## Limitations and Future Improvements

Although WorkMate AI implements the core HR and IT helpdesk functionalities, there are several areas that can be improved:

- **Authentication:** The current implementation uses a configured demo employee identity. A complete authentication system with individual employee login and access management can be added.
- **RAG Accuracy:** Retrieval performance can be improved by experimenting with chunk sizes, embedding models, and similarity thresholds using a larger policy dataset.
- **PII Protection:** Current PII detection covers common formats such as email addresses, phone numbers, PAN, and Aadhaar. Additional sensitive information patterns can be supported.
- **Automated Testing:** The current evaluation includes manual test cases. Automated regression tests can be added to validate agent behavior consistently.
- **Voice Interaction:** Voice functionality currently relies on browser-provided speech recognition and speech synthesis APIs. Additional browser compatibility and error handling can be explored.
- **Ticket Creation:** A helpdesk ticket creation feature can be integrated to allow employees to raise HR or IT support requests directly through the assistant.
  
**Evaluation Note:** These results reflect the tested scenarios and do not guarantee production-level security or accuracy.
