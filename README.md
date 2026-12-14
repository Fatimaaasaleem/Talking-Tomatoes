# 🍅 Talking Tomatoes

### Your Personal AI-Powered Movie & TV Companion

Talking Tomatoes is an AI-powered entertainment companion designed to make discovering, tracking, and managing movies and television shows more interactive and personalised.

Instead of relying on traditional search interfaces, users can communicate naturally with an AI companion to discover content, receive personalised recommendations, manage their watchlists, record viewing history, and rate titles.

The application combines Large Language Models (LLMs), conversational tool calling, TMDB metadata, a personalised recommendation engine, and a persistent SQLite database to create an integrated entertainment experience.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [AI Companion Architecture](#ai-companion-architecture)
- [Algorithms and Core Logic](#algorithms-and-core-logic)
- [Recommendation System](#recommendation-system)
- [Database Design](#database-design)
- [Application Interface](#application-interface)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [Running Tests](#running-tests)
- [Environment Variables](#environment-variables)
- [Current Limitations](#current-limitations)
- [Future Improvements](#future-improvements)

---

## Overview

Finding something worth watching can be surprisingly difficult.

Traditional entertainment platforms generally rely on browsing, predefined filters, and recommendation feeds. Talking Tomatoes introduces a conversational approach where users can describe what they want to watch, discuss their preferences, and manage their entertainment library through natural language.

The application maintains a persistent record of each user's entertainment preferences and viewing activity.

The AI companion can:

- Understand natural-language requests.
- Search for movies and television shows.
- Retrieve detailed information about titles.
- Discover similar content.
- Generate personalised recommendations.
- Access the user's watchlist and viewing history.
- Record watched titles and personal ratings.
- Update library information through conversational interactions.
- Provide spoiler-conscious information about television shows.

The goal is to create a companion that understands not only what users want to watch, but also what they have already watched and what they enjoy.

---

## Features

### 1. AI Entertainment Companion

The conversational AI is the central component of Talking Tomatoes.

Users can interact with it naturally instead of navigating multiple forms and filters.

Example interactions:

- "Recommend some psychological thrillers with unexpected endings."
- "Find movies similar to Interstellar."
- "What should I watch based on my previous ratings?"
- "Add Inception to my watchlist."
- "I watched Breaking Bad and would rate it 10/10."
- "Show me the movies I have already watched."

The companion uses an LLM-powered tool-calling architecture to translate conversational requests into actual application operations.

It does not simply generate responses. It can retrieve information and execute supported database operations.

### 2. Movie and TV Discovery

Talking Tomatoes integrates with **The Movie Database (TMDB)** to retrieve entertainment metadata.

Supported functionality includes:

- Movie search.
- Television show search.
- Genre-based discovery.
- Release-year filtering.
- Rating-based filtering.
- Detailed movie information.
- Detailed television information.
- Similar-title discovery.

Media information includes titles, release dates, genres, descriptions, ratings, and poster information.

### 3. Personalised Recommendations

The recommendation system considers user preferences and previous interactions.

Recommendations can take into account:

- Liked genres.
- Disliked genres.
- Minimum rating preferences.
- Existing library entries.
- Previously watched titles.
- Recommendation feedback.

The system excludes titles that users have already added to their library and titles they have explicitly rejected.

### 4. Watchlist and Personal Library

Users can organise their entertainment collection into different categories.

Supported statuses include:

- Watchlist
- Currently Watching
- Completed
- Dropped

Additional functionality includes:

- Adding movies and television shows.
- Removing titles.
- Updating viewing status.
- Marking favourites.
- Tracking television viewing progress.

### 5. Viewing History

The application maintains a separate viewing history containing previously watched titles.

Users can record viewing activity through the AI companion.

The system supports:

- Recording watched movies and shows.
- Maintaining viewing timestamps.
- Recording personal ratings.
- Supporting multiple viewing events.
- Retrieving recent viewing activity.

Viewing history and library status are maintained separately to preserve their distinct purposes.

### 6. Personal Ratings

Users can rate movies and television shows on a scale of 0–10.

The My Ratings section provides:

- A collection of personally rated titles.
- Personal rating information.
- TMDB metadata.
- Rating updates.
- Rating removal without deleting viewing history.

### 7. Spoiler-Conscious TV Companion

The companion includes television-specific functionality designed to respect the user's viewing progress.

It can retrieve season and episode information while considering the user's recorded progress.

The application uses the convention that the current season and episode represent the last episode watched.

This helps the companion avoid revealing information from episodes beyond the user's recorded progress.

### 8. Recommendation Feedback

Users can provide feedback on recommendations.

Supported feedback categories:

- Liked
- Disliked
- Not Interested

Feedback is stored persistently and used by the recommendation system to refine future suggestions.

### 9. Conversation Management

The application supports conversational interactions through:

- Home companion.
- Dedicated AI chat interface.
- Conversation history within the active session.
- New conversation functionality.
- Conversation reset functionality.

The companion also maintains a bounded conversation context to prevent unlimited conversation growth.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive frontend |
| SQLite | Persistent relational database |
| OpenAI-compatible API | LLM communication |
| DeepSeek | Primary AI provider |
| Groq | Secondary AI provider |
| TMDB API | Movie and television metadata |
| Requests / HTTP client | External API communication |
| Pytest | Automated testing |
| Git & GitHub | Version control |

The AI providers are accessed through an OpenAI-compatible client interface, allowing the application to communicate with different providers using a consistent API structure.

---

## System Architecture

Talking Tomatoes follows a modular architecture that separates the user interface, AI functionality, external API communication, and database operations.

### High-Level Architecture

```text
                 USER
                   |
                   v
          STREAMLIT FRONTEND
                   |
          +--------+--------+
          |                 |
          v                 v
      UI PAGES         AI CHAT INTERFACE
          |                 |
          |                 v
          |          COMPANION SERVICE
          |                 |
          |                 v
          |           AI AGENT
          |                 |
          |          TOOL EXECUTOR
          |                 |
          |       +---------+---------+
          |       |                   |
          |       v                   v
          |    TMDB API          DATABASE TOOLS
          |       |                   |
          |       v                   v
          |   MEDIA DATA          SQLITE DB
          |                           |
          +---------------------------+
```

### Architectural Components

**Frontend Layer**

Responsible for rendering pages, handling user interactions, and displaying entertainment information.

**Companion Service Layer**

Provides a consistent interface between the frontend and AI functionality.

**AI Agent Layer**

Processes conversational requests and determines which tools are required.

**Tool Execution Layer**

Executes supported operations, including media searches, recommendation retrieval, and database interactions.

**TMDB Integration Layer**

Retrieves movie and television metadata.

**Database Layer**

Maintains persistent user preferences, library information, viewing history, ratings, and recommendation feedback.

---

## AI Companion Architecture

The AI companion uses an iterative tool-calling architecture.

Rather than relying entirely on the LLM to answer questions from its internal knowledge, the agent can request application tools to retrieve accurate information and perform operations.

### Agent Workflow

1. The user submits a natural-language message.
2. The message is added to the conversation context.
3. The LLM analyses the request.
4. If additional information or an action is required, the model generates a tool call.
5. The tool executor identifies and executes the requested operation.
6. The tool result is returned to the LLM.
7. The LLM processes the result and can request additional tools when necessary.
8. The final response is returned to the frontend.

The tool-calling process is bounded by a maximum iteration limit to prevent uncontrolled execution loops.

### Supported Tool Categories

**Media Discovery**
- Movie search.
- TV search.
- Movie discovery.
- TV discovery.
- Movie details.
- TV details.
- Similar-title discovery.

**User Information**
- Retrieve user preferences.
- Retrieve personal library.
- Retrieve viewing history.
- Retrieve recommendation feedback.

**Library Management**
- Add titles.
- Update library status.
- Manage favourites.
- Remove titles.

**Viewing Management**
- Record viewing activity.
- Update personal ratings.
- Clear personal ratings.

**Recommendations**
- Retrieve personalised recommendations.
- Record recommendation feedback.
- Remove recommendation feedback.

**Television Information**
- Retrieve season information.
- Retrieve episode information.
- Respect recorded viewing progress.

---

## Algorithms and Core Logic

Talking Tomatoes combines conversational AI with deterministic application logic.

The following algorithms and techniques form the core of its functionality.

### 1. Iterative LLM Tool-Calling Algorithm

The AI companion follows an iterative execution process.

Conceptually:

```python
messages = conversation_history

for iteration in range(MAX_ITERATIONS):

    response = llm.generate(messages)

    if not response.contains_tool_calls:
        return response.content

    for tool_call in response.tool_calls:

        result = execute_tool(tool_call)

        messages.append(result)

return final_response
```

The actual implementation includes provider communication, message formatting, tool-call handling, and error management.

**Purpose:**

Allows the AI to perform multiple operations within one conversational request rather than relying on a single model response.

For example, a request for personalised recommendations may require retrieving preferences, checking existing library entries, and obtaining movie candidates.

### 2. Preference-Based Recommendation Filtering

The recommendation engine uses user-defined preferences and database information to identify relevant candidates.

The process considers:

- Preferred genres.
- Excluded genres.
- Minimum TMDB rating preferences.
- Existing library entries.
- Previous negative recommendation feedback.

Conceptually:

```text
Candidate Titles
       |
       v
Apply Genre Preferences
       |
       v
Apply Minimum Rating
       |
       v
Exclude Existing Library Titles
       |
       v
Exclude Disliked Titles
       |
       v
Exclude Not Interested Titles
       |
       v
Return Recommendations
```

This is a rule-based filtering approach supported by TMDB discovery capabilities.

It does not require training a separate machine-learning model.

### 3. Similarity-Based Media Discovery

The application uses TMDB's similar-title functionality to discover content related to a selected movie or television show.

This allows users to explore titles based on an existing title rather than manually specifying every preference.

The similarity calculations themselves are provided by TMDB; Talking Tomatoes integrates the resulting metadata into its discovery workflow.

### 4. Viewing History Deduplication

Viewing history can contain multiple records for the same title because users may watch something more than once.

For summary and taste-analysis purposes, duplicate title entries are grouped using:

```python
(tmdb_id, media_type)
```

This distinguishes movies and television shows even when their identifiers overlap.

The grouping process:

1. Retrieves viewing history.
2. Groups records by TMDB ID and media type.
3. Preserves the latest relevant viewing information.
4. Uses the latest available non-null personal rating.
5. Produces a unique-title collection.

This prevents repeated viewing events from artificially increasing the number of unique titles in the user's collection.

### 5. Personal Rating Aggregation

The ratings system retrieves viewing-history records and groups them by title.

Because multiple viewing events may exist, the system selects the latest non-null rating for each unique title.

This ensures that the My Ratings page displays one current personal rating per title instead of duplicating titles for every viewing event.

### 6. Conversation Context Management

The AI companion maintains a bounded conversation context.

A maximum number of recent user turns is retained to balance:

- Conversation continuity.
- Context relevance.
- API token usage.
- Response efficiency.

Older conversation content is excluded from the active context window when the configured limit is exceeded.

### 7. Spoiler Protection Logic

The television companion uses stored viewing progress to establish a boundary for spoiler-sensitive responses.

The user's recorded progress identifies the last watched season and episode.

Information beyond that progress should not be revealed by spoiler-sensitive episode and season tools.

### 8. Database Validation and Integrity

Database operations use validation and relational constraints to maintain consistent records.

Examples include:

- Validating user identifiers.
- Validating TMDB identifiers.
- Restricting media types to supported values.
- Validating personal ratings between 0 and 10.
- Restricting recommendation feedback to supported categories.
- Maintaining user-specific database operations.
- Using parameterised SQL queries.

These mechanisms reduce invalid data entry and help preserve database integrity.

---

## Recommendation System

The recommendation system is an important component of Talking Tomatoes.

It combines external media discovery with user-specific preference information.

### Recommendation Inputs

| Input | Description |
|---|---|
| Liked Genres | Genres preferred by the user |
| Disliked Genres | Genres the user wants to avoid |
| Minimum Rating | Minimum acceptable TMDB rating |
| Personal Library | Titles already stored by the user |
| Recommendation Feedback | Previous likes and dislikes |
| Media Type | Movie or television show |

### Recommendation Process

The system retrieves candidate titles through TMDB and applies preference-based filtering.

Titles already present in the user's library are excluded.

Titles marked as disliked or not interested are also excluded.

The resulting recommendations are returned to the AI companion, which presents them in a conversational format.

### Important Technical Distinction

The current recommendation engine is a **preference-based, rule-driven recommendation system**.

It is not currently a trained collaborative-filtering model, neural recommendation model, or matrix-factorisation system.

The LLM provides the conversational interface and helps interpret user intent, while application logic and TMDB handle recommendation retrieval and filtering.

This separation makes recommendation behaviour easier to understand, test, and maintain.

---

## Database Design

Talking Tomatoes uses SQLite for persistent data storage.

The database separates different types of user information into dedicated tables.

### Core Database Entities

| Entity | Purpose |
|---|---|
| Users | Stores user account information |
| User Preferences | Stores entertainment preferences |
| User Genres | Stores liked and disliked genres |
| User Library | Stores watchlist and library entries |
| Viewing History | Records viewing events |
| Recommendation Feedback | Stores user feedback on recommendations |

### User Library

The library maintains information such as:

- TMDB ID.
- Media type.
- Viewing status.
- Favourite status.
- Television viewing progress.
- Date added.

### Viewing History

Viewing history is maintained separately from the library.

It supports:

- Multiple viewing events.
- Viewing timestamps.
- Personal ratings.
- User-specific history retrieval.

### Recommendation Feedback

Recommendation feedback records a user's interaction with a suggested title.

The system supports:

- Liked.
- Disliked.
- Not Interested.

Feedback can be updated or removed.

### Data Integrity

Database operations use SQLite transactions, validation, parameterised queries, and relational constraints where appropriate.

User-specific queries ensure that operations are scoped to the relevant user.

---

## Application Interface

Talking Tomatoes uses Streamlit to provide an interactive application.

The interface follows a dark, cinema-inspired visual theme with warm charcoal backgrounds and tomato-coral accents.

### Application Pages

| Page | Functionality |
|---|---|
| Home | Main entertainment dashboard and companion |
| Discover | Movie and TV discovery |
| My Watchlist | Manage saved entertainment |
| My Library | View collection, viewing history, and taste statistics |
| Chat with AI | Dedicated conversational interface |
| Profile & Settings | Profile information and conversation settings |
| My Ratings | View, update, and clear personal ratings |

The application uses reusable components for media cards, shared styling, and conversational interactions.

---

## Project Structure

Talking Tomatoes follows a modular architecture that separates the frontend, conversational AI services, agent execution, database operations, external API integration, and automated testing.

```text
Talking-Tomatoes/
│
├── frontend/
│   │
│   ├── companion/
│   │   ├── local_service.py
│   │   └── service.py
│   │
│   ├── dev/
│   │   └── preview_cards.py
│   │
│   ├── pages/
│   │   ├── discover.py
│   │   ├── home.py
│   │   ├── my_library.py
│   │   ├── ratings.py
│   │   ├── settings.py
│   │   └── watchlist.py
│   │
│   ├── ui/
│   │   ├── cards.py
│   │   ├── chat.py
│   │   ├── components.py
│   │   ├── ratings.py
│   │   └── styles.py
│   │
│   ├── app.py
│   ├── config.py
│   └── requirements.txt
│
├── src/
│   │
│   ├── agent/
│   │   ├── prompts.py
│   │   └── tool_executor.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   ├── operations.py
│   │   └── schema.py
│   │
│   ├── services/
│   │   └── tmdb_client.py
│   │
│   └── tools/
│       ├── database_tools.py
│       ├── movie_discovery.py
│       ├── recommendations.py
│       └── tool_schemas.py
│
├── tests/
│
├── data/
│   └── talking_tomatoes.db
│
├── .streamlit/
├── .env
├── .gitignore
├── requirements.txt
├── run_groq.py
└── README.md
```

### Directory Responsibilities

**`frontend/` — Application Interface**

Contains the Streamlit application and all frontend functionality.

- `app.py`: Main application entry point, session initialization, navigation, and page routing.
- `pages/`: Individual application pages, including Home, Discover, Watchlist, My Library, My Ratings, and Profile & Settings.
- `ui/`: Reusable interface components, media cards, chat rendering, rating components, and global styling.
- `companion/`: Service interfaces and the local AI companion implementation.
- `dev/`: Development utilities and UI previews.
- `config.py`: Frontend configuration.

**`src/agent/` — AI Agent**

Contains the conversational agent's instructions and tool execution logic.

- `prompts.py`: System prompts and behavioural instructions for the AI companion.
- `tool_executor.py`: Handles LLM tool calls, executes requested operations, and manages iterative agent interactions.

**`src/database/` — Database Layer**

Responsible for SQLite database connectivity, schema definition, and data operations.

- `connection.py`: Database connection management.
- `schema.py`: Database table definitions and relationships.
- `operations.py`: Database operations for users, preferences, libraries, viewing history, ratings, and recommendation feedback.

**`src/services/` — External Services**

- `tmdb_client.py`: Communicates with TMDB to retrieve movie and television metadata.

**`src/tools/` — Application Tools**

Contains the operations exposed to the AI agent.

- `database_tools.py`: Provides database-related functionality to the agent.
- `movie_discovery.py`: Handles movie and television discovery operations.
- `recommendations.py`: Implements recommendation retrieval and filtering logic.
- `tool_schemas.py`: Defines the tool specifications and parameters available to the LLM.

**`tests/` — Automated Testing**

Contains tests covering database operations, AI agent functionality, tool execution, discovery, recommendations, and companion services.

**`data/` — Local Data Storage**

Contains the SQLite database used for persistent application data during local development.

**Root Configuration Files**

- `requirements.txt`: Root-level Python dependencies.
- `frontend/requirements.txt`: Frontend-specific dependency file.
- `.env`: Environment variables and API credentials. Must not be committed.
- `.gitignore`: Specifies files and directories excluded from version control.
- `run_groq.py`: Groq-related execution or development utility.
- `.streamlit/`: Streamlit application configuration.

---

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Fatimaaasaleem/Talking-Tomatoes.git
```

Navigate into the project:

```bash
cd Talking-Tomatoes
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Add the required API credentials and configuration values.

Example:

```env
DEEPSEEK_API_KEY=your_deepseek_api_key
GROQ_API_KEY=your_groq_api_key

DEEPSEEK_MODEL=your_configured_primary_model
GROQ_MODEL=your_configured_secondary_model

TMDB_API_KEY=your_tmdb_api_key
```

Use the exact environment-variable names and default model values defined in the current configuration files.

Never commit API keys or other secrets to GitHub.

### 5. Run the Application

From the project root:

```bash
python -m streamlit run frontend/app.py
```

The application will open in your browser.

---

## Running Tests

Talking Tomatoes includes automated tests for its database operations, recommendation functionality, AI agent, tool execution, and companion services.

Run the complete test suite:

```bash
pytest -q
```

For more detailed output:

```bash
pytest -v
```

The test suite covers functionality such as:

- Database operations.
- User data isolation.
- Library management.
- Viewing history.
- Rating updates and validation.
- Movie and television discovery.
- Personalised recommendations.
- Recommendation feedback.
- AI agent behaviour.
- Tool execution.
- Companion functionality.

External API behaviour should also be tested separately because automated unit tests do not necessarily verify live provider availability.

---

## Environment Variables

| Variable | Purpose |
|---|---|
| `DEEPSEEK_API_KEY` | Primary AI provider authentication |
| `GROQ_API_KEY` | Secondary AI provider authentication |
| `DEEPSEEK_MODEL` | Configured primary model |
| `GROQ_MODEL` | Configured secondary model |
| `TMDB_API_KEY` | TMDB API authentication |

Some variables may have defaults defined in the application configuration.

The secondary AI provider must be configured for fallback availability.

Automatic provider failover should be verified under actual provider failure conditions before production deployment.

---

## Current Limitations

Talking Tomatoes is an actively developed project.

Current development considerations include:

- The application currently uses a development user configuration.
- Full production authentication and account management are not yet implemented.
- AI provider availability depends on external API services and usage limits.
- TMDB metadata depends on external API availability.
- Automatic provider failover requires dedicated integration testing.
- The recommendation system currently uses preference-based filtering rather than a trained machine-learning recommendation model.
- Deployment and production configuration remain separate from local development.

---

## Future Improvements

Potential future development includes:

- Full user authentication and account management.
- Multi-user production support.
- Improved recommendation ranking.
- More advanced preference-learning mechanisms.
- Enhanced recommendation explanations.
- Expanded viewing analytics.
- Improved conversation persistence.
- Production deployment.
- Additional automated integration tests.
- More robust provider failover and monitoring.

---

## Acknowledgements

- **The Movie Database (TMDB)** for movie and television metadata.
- **DeepSeek** for primary LLM functionality.
- **Groq** for secondary LLM provider integration.
- **Streamlit** for the interactive frontend framework.
- **Python and SQLite** for application logic and persistent data storage.

This product uses the TMDB API but is not endorsed or certified by TMDB.

---
## Created By

**Fatima Saleem** — Concept, Design & Development

Talking Tomatoes is an independently developed project, built from concept to implementation.

## Acknowledgements

- **TMDB** — Movie and TV metadata.
- **DeepSeek & Groq** — AI provider integration.
- **Streamlit, Python & SQLite** — Application technologies.

This product uses the TMDB API but is not endorsed or certified by TMDB.