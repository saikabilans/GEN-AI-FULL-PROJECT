# FreshMart Business Operations Agent

## Detailed Capstone Project README

**Project:** FreshMart Business Operations Agent\
**Backend:** Python and FastAPI\
**Frontend:** HTML, CSS and JavaScript\
**AI integration:** Google Gemini API\
**Database:** PostgreSQL\
**Vector database:** Qdrant

------------------------------------------------------------------------

## 1. Introduction

The FreshMart Business Operations Agent is a capstone project that
brings several business and artificial intelligence concepts together in
one application.

A business usually stores information in different places. Sales
information may be kept in spreadsheets, customer details in CSV files,
support requests in JSON files, and company policies in documents.
Finding the correct information and understanding it can take time.

This project aims to make that work easier. A user can open the
FreshMart web application, ask a question, and receive a response from
the backend. Depending on the question and the code connected to the
application, the backend may use a data calculation, a machine-learning
function, a document-analysis service, a RAG workflow, or a
business-agent function.

The project is divided into six tasks. Each task focuses on a different
part of the solution. The tasks can be developed and tested separately,
then connected through the backend where the required routes and
services are implemented.

**Note:** This README explains the project structure and intended
workflows. The exact features available depend on the code currently
present in the local project. A feature should be considered integrated
only after its route and functionality have been tested.

## 2. Project Objectives

The main objectives are:

1.  Read and organise business datasets.
2.  Clean data and prepare it for analysis.
3.  Explore sales, customer and other business information.
4.  Use machine-learning workflows for supported predictions and
    segmentation.
5.  Analyse customer-support tickets.
6.  Use Gemini to assist with business-document analysis.
7.  Retrieve useful information from documents through a RAG workflow.
8.  Build an agent workflow that can select supported tools and apply
    checks, approvals and audit recording.
9.  Provide a simple browser interface so users can interact with the
    application.

## 3. How the Application Works

The project has three main parts.

### 3.1 Frontend --- what the user sees

The frontend is the web page opened in the browser. It contains the
headings, chat area, text box, buttons and other interface elements.

It uses three standard web technologies:

-   **HTML** defines the structure of the page.
-   **CSS** controls the design, colours, spacing and layout.
-   **JavaScript** responds to user actions and sends requests to the
    backend.

This project uses plain HTML, CSS and JavaScript. React is not required.

### 3.2 Backend --- where requests are processed

The backend is written in Python using FastAPI. It receives requests
from the frontend, calls the relevant Python functions or services, and
returns a response.

For example, when a user sends a chat message:

1.  JavaScript reads the message from the text box.
2.  JavaScript sends the message to the FastAPI backend.
3.  The chat route receives the request.
4.  The route calls the configured service.
5.  The backend prepares a response.
6.  JavaScript displays that response in the chat area.

### 3.3 Data and AI services

The backend can use project datasets, Python task modules, PostgreSQL,
Gemini and Qdrant where those services are configured. Different
requests use different services; one request does not necessarily use
every part of the project.

``` text
User
  |
  v
Frontend (HTML, CSS, JavaScript)
  |
  | HTTP request
  v
FastAPI Backend
  |
  +---- Data ingestion and analytics
  +---- Machine-learning functions
  +---- Ticket intelligence
  +---- Document analysis and Gemini
  +---- RAG retrieval and Qdrant
  +---- Business-agent workflow
  |
  v
Backend response
  |
  v
Frontend displays the result
```

## 4. Project Folder Structure

The main project folder is `Gen_ai_full_project`.

``` text
Gen_ai_full_project/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── config.py
│   ├── schemas.py
│   ├── auth.py
│   ├── middleware.py
│   ├── routes/
│   │   ├── health.py
│   │   ├── chat.py
│   │   ├── documents.py
│   │   ├── prediction.py
│   │   ├── search.py
│   │   └── tickets.py
│   └── services/
│       ├── database_service.py
│       ├── Genai_service.py
│       └── rag_service.py
│
├── data/
│   ├── raw/
│   └── processed/
├── documents/
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── models/
├── reports/
├── task1_data_ingestion/
├── task2_machine_learning/
├── task3_ticket_intelligence/
├── task4_document_analyser/
├── task5_rag_assistant/
├── task6_business_agent/
├── tests/
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── main.py
└── README.md
```

Some task folders contain additional Python files. Keep those files in
their existing locations unless the related import statements are also
updated.

### Purpose of the main folders

  -----------------------------------------------------------------------
  Folder                              Purpose
  ----------------------------------- -----------------------------------
  `backend/`                          FastAPI application, API routes,
                                      configuration and service functions

  `data/raw/`                         Original business datasets

  `data/processed/`                   Cleaned or transformed datasets

  `documents/`                        Business documents used by document
                                      analysis or RAG

  `frontend/`                         Browser interface files

  `models/`                           Saved machine-learning models, when
                                      generated

  `notebooks/`                        Optional experiments and data
                                      exploration

  `reports/`                          Charts and analysis reports

  `task1_...` to `task6_...`          Code for the six capstone tasks

  `tests/`                            Automated tests
  -----------------------------------------------------------------------

## 5. Task 1 --- Data Ingestion and Analytics

**Folder:** `task1_data_ingestion/`

### Purpose

Before business information can be analysed, the application needs to
read it and prepare it. Task 1 focuses on loading source data, checking
its quality, cleaning it and producing useful summaries.

### Main files

-   `ingestion.py` reads or imports the source datasets.
-   `cleaning.py` contains data-cleaning steps.
-   `analytics.py` contains calculations and business summaries.

### Example input datasets

The project data discussed during development includes:

-   `customers.csv` --- customer records.
-   `sales.csv` --- sales transaction records.
-   `employees.xlsx` --- employee information.
-   `products.csv` --- product information.
-   `company_details.json` --- company details.
-   `support_tickets.json` --- customer-support requests.

The column names and file paths must match what the Python code expects.

### Output and importance

Cleaned data may be saved in `data/processed/`, and reports may be saved
in `reports/`, depending on the implementation. This task is important
because incorrect or inconsistent input data can lead to incorrect
calculations and predictions.

## 6. Task 2 --- Machine Learning

**Folder:** `task2_machine_learning/`

### Purpose

Machine learning uses patterns in existing data to make predictions or
group similar records. Task 2 contains the project's machine-learning
workflows.

### Main files

-   `preprocessing.py` prepares data for machine-learning tasks.
-   `churn.py` contains the customer-churn workflow.
-   `revenue.py` contains the revenue-related prediction workflow.
-   `segmentation.py` contains the customer-segmentation workflow.

### Main concepts

**Customer churn:** Churn refers to customers who stop buying from or
using a business. A churn model may help identify customers who could be
at risk, depending on the available data and model.

**Revenue prediction:** A model uses selected input data to estimate a
revenue-related value. Its performance should be checked using
appropriate evaluation methods.

**Customer segmentation:** Segmentation groups customers according to
similarities in their data. These groups may help a business understand
different customer patterns.

### Output

The task may produce predictions, customer groups, evaluation results or
saved model files. Model files may be kept in `models/` and reports in
`reports/`, depending on the code. A prediction is an estimate, not a
guarantee.

## 7. Task 3 --- Ticket Intelligence

**Folder:** `task3_ticket_intelligence/`

### Purpose

Customer-support teams receive questions, complaints and requests. Task
3 is intended to help organise and understand support-ticket
information.

### Main files

-   `classifier.py` contains ticket-classification logic.
-   `entities.py` contains logic for finding useful details in ticket
    text.
-   `sentiment.py` contains sentiment-analysis logic.

### Main concepts

-   **Ticket classification:** Assigning a ticket to a category based on
    its content.
-   **Entity extraction:** Finding important details in the text, such
    as a product name or order reference, if supported by the code.
-   **Sentiment analysis:** Estimating whether the text expresses a
    positive, negative or neutral feeling.

These functions can help a support team organise incoming requests.
Important or unclear tickets should still be reviewed by a person.

## 8. Task 4 --- Document Analyser

**Folder:** `task4_document_analyser/`

### Purpose

Businesses use documents for policies, product information, procedures,
company details and reports. Task 4 focuses on analysing document
content with AI assistance.

### Main files

-   `analyser.py` contains the document-analysis workflow.
-   `prompts.py` contains the instructions used to guide the AI
    response.

### Gemini integration

The project uses the Google Gemini API for AI-assisted responses where
configured. The Gemini service is kept in the backend service layer so
that API communication is separate from the route code.

The API key belongs in the local `.env` file. Do not write it directly
in Python source code or commit it to a public repository.

### Typical workflow

1.  The user selects or provides a supported document.
2.  The backend receives the document or its reference.
3.  The analysis code extracts or prepares the text.
4.  The configured prompt and text are sent to the Gemini service.
5.  Gemini returns a generated result.
6.  The backend sends the result to the frontend.

The supported file types and request format depend on the current
document route and analyser code. AI-generated summaries may contain
mistakes, so check important details against the original document.

## 9. Task 5 --- RAG Assistant

**Folder:** `task5_rag_assistant/`

### What is RAG?

RAG means **Retrieval-Augmented Generation**. It is a method that
searches selected documents for relevant information before asking a
language model to prepare an answer using that information.

### Main files

-   `document_loader.py` loads supported documents.
-   `chunking.py` divides long text into smaller sections called chunks.
-   `embeddings.py` converts text into numerical representations.
-   `retrieval.py` searches for relevant chunks.
-   `chat.py` contains the question-and-answer workflow.
-   `api.py` contains API-related functionality.
-   `index_documents.py` prepares and indexes documents.
-   `evaluate.py` contains retrieval evaluation logic.

### What are embeddings?

An embedding represents text as a list of numbers. Text with related
meaning can have similar embeddings. This makes it possible to search
for relevant information by meaning, not only by exact word matching.

### What is Qdrant?

Qdrant is a vector database. It stores and searches embeddings when the
RAG workflow is configured to use it.

The local development setup discussed for this project used a collection
named `freshmart_knowledge`. Confirm the actual collection name and
storage settings in the current code.

### Typical RAG workflow

1.  Load the source documents.
2.  Extract the text.
3.  Split the text into chunks.
4.  Generate an embedding for each chunk.
5.  Store the embeddings and related information in Qdrant.
6.  Receive a user's question.
7.  Generate an embedding for the question.
8.  Retrieve relevant document chunks.
9.  Use the retrieved content to prepare an answer.
10. Return the answer to the user.

RAG can help answer questions using selected business documents. The
result depends on the quality and freshness of those documents and on
the retrieval configuration.

## 10. Task 6 --- Business Operations Agent

**Folder:** `task6_business_agent/`

### Purpose

An AI agent is designed to work toward a goal by choosing from available
tools. Instead of only producing a general response, an agent can select
and run a supported operation.

Task 6 contains the business-agent workflow. The implementation
discussed for this project includes goal handling and supporting modules
for checks, approvals and audit information.

### Main files

-   `agent.py` contains the main agent workflow.
-   `approvals.py` contains approval-related functions.
-   `audit.py` contains audit-record functions.

The folder may also contain supporting modules for tools, guardrails,
memory and usage limits.

### Important concepts

-   **Tools:** Functions the agent can use to perform supported
    operations.
-   **Guardrails:** Checks that help validate requests and responses.
-   **Approvals:** A review step for actions that should not happen
    automatically.
-   **Audit records:** Records that help explain what happened during an
    agent run.
-   **Memory:** Information retained by the workflow according to the
    implementation.
-   **Usage limits:** Controls on how much work an agent run can
    perform.

### Typical workflow

1.  The user provides a business goal.
2.  The agent checks the input.
3.  The agent selects an available tool.
4.  The operation runs according to its rules.
5.  An approval is requested if required.
6.  Relevant execution details are recorded.
7.  The agent returns a response.

Do not assume that the agent can send emails, change records or perform
external actions unless the required tools are configured and tested.

## 11. Backend Details

**Folder:** `backend/`

The backend connects the browser interface to the Python task modules.

### Main backend files

-   `main.py` creates the FastAPI application and registers routes.
-   `database.py` provides database connection support.
-   `config.py` contains application configuration.
-   `schemas.py` defines request and response data formats.
-   `auth.py` contains authentication-related functionality, if enabled.
-   `middleware.py` contains middleware used by the application.

### API route files

  File              Intended responsibility
  ----------------- ------------------------------
  `health.py`       Application health or status
  `chat.py`         Chat messages
  `documents.py`    Document-related requests
  `prediction.py`   Prediction-related requests
  `search.py`       Search requests
  `tickets.py`      Support-ticket requests

The chat endpoint tested during development was:

``` http
POST /api/chat
```

The frontend sends a JSON request containing a `message` field. The
route calls the configured service and returns a response. Check the
current route and service files for the exact response format.

### Backend services

-   `database_service.py` handles database-related operations.
-   `Genai_service.py` communicates with the configured Gemini API.
-   `rag_service.py` contains RAG-related service functionality.

### FastAPI documentation

When the backend is running, open:

``` text
http://127.0.0.1:8000/docs
```

This interactive page lists the routes registered by the running
application. Select a route, choose **Try it out**, enter the required
values and select **Execute** to test it.

## 12. Frontend Details

**Folder:** `frontend/`

The frontend provides the page users interact with.

### `index.html`

Defines the page structure, including headings, sections, input fields,
buttons and the chat area.

### `style.css`

Controls the visual design, including colours, fonts, spacing, message
bubbles and layout.

### `script.js`

Controls the page behaviour. It can listen for button clicks, read the
user's message, send requests to FastAPI, receive responses, display
chat messages, load data and show errors.

### Local addresses

  Part                Address
  ------------------- -----------------------------------
  Frontend            `http://127.0.0.1:5500/frontend/`
  Backend             `http://127.0.0.1:8000`
  API documentation   `http://127.0.0.1:8000/docs`

The API base URL in `script.js` must match the address where FastAPI is
running. The backend CORS configuration must allow the frontend's
origin.

## 13. Understanding the Data and Documents Folders

The `data/` folder is for structured datasets, such as CSV, Excel and
JSON files.

-   `data/raw/` stores original source files.
-   `data/processed/` stores cleaned or transformed data created by the
    project.

The `documents/` folder is for business documents that may be read or
analysed as text, such as company policies, product information and
reports.

Keeping these folders separate makes it easier to identify whether a
file is a dataset or a document. Always use the file paths expected by
the code.

## 14. Environment Configuration

Create a local `.env` file in the project root. Keep private keys and
passwords in this file, not in Python source code.

Example `.env.example`:

``` env
# Gemini API
GEMINI_API_KEY=replace_with_your_own_key
GEMINI_MODEL=replace_with_a_supported_model_id

# PostgreSQL
DB_HOST=localhost
DB_PORT=5432
DB_NAME=enterprise_ai_db
DB_USER=your_database_user
DB_PASSWORD=your_database_password

# Optional limits, if used by your code
MAX_ITERATIONS=15
MAX_TOKENS=4000

# Qdrant, if used by your code
QDRANT_DIR=./qdrant_data
```

Use the exact variable names that your Python files read. These are
example placeholders, not working credentials. The Gemini model ID must
be one supported by your API key and installed SDK.

Add `.env` to `.gitignore`. Keep `.env.example` free of real secrets.
Never share a real API key or database password in screenshots or public
messages.

## 15. Installation

These instructions are for Windows, VS Code and PowerShell.

### Step 1 --- Open the project

Open `Gen_ai_full_project` in VS Code. Open **Terminal → New Terminal**.
Make sure the terminal is in the project root, where `requirements.txt`
is located.

### Step 2 --- Create a virtual environment

``` powershell
python -m venv venv
```

A virtual environment keeps this project's Python packages separate from
other projects.

### Step 3 --- Activate it

``` powershell
.\venv\Scripts\Activate.ps1
```

After activation, the terminal usually displays `(venv)` at the
beginning of the prompt.

### Step 4 --- Install the packages

``` powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5 --- Configure `.env`

Create `.env` in the project root and enter the settings required by
your code.

### Step 6 --- Check Python

``` powershell
python --version
pip --version
```

## 16. Run the Backend and Frontend

Keep the backend and frontend running in two separate VS Code terminals.

### Terminal 1 --- Backend

Activate the virtual environment first, if needed.

If the root-level `main.py` imports the FastAPI application as `app`
from `backend.main`, run:

``` powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

If the FastAPI application is defined directly in `backend/main.py` and
you are not using the root entry point, the command may instead be:

``` powershell
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Use the command that matches the location of the actual FastAPI `app`
object. Do not start two servers on the same port.

Open the API documentation:

``` text
http://127.0.0.1:8000/docs
```

### Terminal 2 --- Frontend

Open a second terminal in the project root and run:

``` powershell
python -m http.server 5500
```

Open the frontend:

``` text
http://127.0.0.1:5500/frontend/
```

Keep both terminals open while testing. Closing a terminal stops the
server running in that terminal.

## 17. Manual Testing

After starting both servers:

1.  Open the frontend URL.
2.  Check that the FreshMart page loads.
3.  Send a simple greeting through the chat box.
4.  Confirm that the user message and assistant response appear.
5.  Ask a question that uses a dataset available to the project.
6.  Compare numeric results with the source data and the calculation in
    the backend.
7.  Open `/docs` and check which API routes are registered.
8.  Test document analysis, search, predictions and ticket functions
    only if their routes are implemented and configured.

### Sales test performed during development

During one development test, the frontend displayed:

-   **Total Sales Revenue:** ₹14,252.00
-   **Total Bills:** 50

This is the result shown by the dataset and code at the time of that
test. It may change if the dataset or calculation changes.

## 18. Automated Tests

**Folder:** `tests/`

Automated tests check selected parts of the application. The project
test folder includes API and task-related test files.

  Test file         Area
  ----------------- --------------------------------
  `conftest.py`     Shared test setup and fixtures
  `test_api.py`     API behaviour
  `test_task1.py`   Task 1
  `test_task2.py`   Task 2
  `test_task3.py`   Task 3
  `test_task4.py`   Task 4
  `test_task5.py`   Task 5
  `test_task6.py`   Task 6

Run all tests from the project root:

``` powershell
python -m pytest -v
```

Run one test file:

``` powershell
python -m pytest tests/test_api.py -v
```

For example, run Task 1 tests:

``` powershell
python -m pytest tests/test_task1.py -v
```

### Understanding test results

-   `PASSED` means that particular test completed successfully.
-   `FAILED` means the test ran but the expected result did not match.
-   `ERROR` means the test could not complete, often because of setup,
    imports or configuration.

A passing test run means the tests that were executed passed. It does
not prove that every possible business workflow is correct. Read each
test file to understand exactly what it checks.

## 19. Troubleshooting

### The frontend page does not open

Check that the frontend server is running. Confirm that the browser
address is:

``` text
http://127.0.0.1:5500/frontend/
```

### The frontend cannot connect to FastAPI

Check that the backend server is running. Open
`http://127.0.0.1:8000/docs`. Then check the API base URL in
`frontend/script.js` and the allowed origins in the backend CORS
configuration.

### A dataset request returns 404

A 404 means the requested file or route was not found at that URL.

Check: 1. The file exists in the project. 2. The URL in `script.js` is
correct. 3. The frontend server is serving the folder you expect. 4. The
backend should provide a route for the data, if the file should not be
served directly.

For example, `/frontend/data/raw/employees.csv` looks for a file inside
the `frontend` folder. Your actual file may be at
`data/raw/employees.csv` in the project root. Correct the URL or
configure an appropriate backend route. Do not move files before
checking the paths expected by the code.

### Gemini returns an error

Check that `.env` is in the expected location, `GEMINI_API_KEY` is set,
the model ID is supported and the required package is installed. Read
the error in the backend terminal. Never share your real key.

### PostgreSQL cannot connect

Check that PostgreSQL is running, the configured database exists, and
the host, port, database name, username and password match your local
settings. Confirm that the required Python database driver is installed.

### RAG cannot find documents

Check that the source documents are in the expected folder, indexing has
been run, and the Qdrant collection name matches the name used by the
retrieval code.

### Pytest reports an import error

Activate the correct virtual environment, install the requirements, and
run pytest from the project root. Check that the import paths match the
actual folder and module names.

## 20. Security and Responsible Use

This project may use customer details, employee information and company
documents. Handle this information carefully.

-   Keep API keys and passwords in `.env`.
-   Do not commit `.env` to source control.
-   Do not publish private company data or customer details.
-   Use only data you are authorised to use.
-   Check AI-generated summaries and predictions before relying on them.
-   Require human review for sensitive or external actions.
-   Keep audit records where the application supports them.
-   Avoid printing secrets or private information in application logs.

## 21. Possible Future Improvements

The project can be improved as development continues. Possible next
steps include:

-   Add more tests for real business calculations.
-   Improve validation of API requests and responses.
-   Show clearer loading messages and errors in the frontend.
-   Add authentication and role-based permissions if required.
-   Evaluate machine-learning predictions using suitable metrics.
-   Test RAG retrieval with known questions and expected source
    documents.
-   Improve agent audit reports.
-   Prepare deployment settings after local testing is stable.

These are suggested improvements, not features that this README claims
are already complete.

## 22. Conclusion

The FreshMart Business Operations Agent is a learning project that
combines six areas:

1.  **Task 1 --- Data Ingestion and Analytics:** reads, prepares and
    summarises business data.
2.  **Task 2 --- Machine Learning:** explores predictions and customer
    segmentation.
3.  **Task 3 --- Ticket Intelligence:** analyses customer-support
    tickets.
4.  **Task 4 --- Document Analyser:** uses AI to help analyse documents.
5.  **Task 5 --- RAG Assistant:** retrieves information from selected
    documents before generating answers.
6.  **Task 6 --- Business Operations Agent:** coordinates supported
    business workflows using tools and checks.

The FastAPI backend connects the Python functionality to the browser.
The frontend is built using HTML, CSS and JavaScript. The tests folder
contains automated checks for the parts of the project covered by the
test suite.

This README is written to help a reader understand the purpose of the
project, identify the important folders, install the required packages,
run the application and test the implemented features.
