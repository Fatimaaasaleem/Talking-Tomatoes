# Talking Tomatoes
### An LLM-Based Tool-Calling Entertainment Recommendation Agent

**Talking Tomatoes** is an AI-powered entertainment companion designed to make movie and television discovery more intelligent, conversational, and personalised.

Instead of relying on traditional search filters or static recommendation lists, the system uses a Large Language Model (LLM) integrated with a tool-calling agent architecture. The agent understands natural-language requests, determines which tools are needed, retrieves information from external services, interacts with a persistent database, and generates responses using the retrieved information and the user's viewing context.

The system combines conversational AI, tool calling, personalised recommendation algorithms, database-backed memory, and spoiler-aware information retrieval into one entertainment platform.

---

# 1. Project Overview

Finding something worth watching can be surprisingly difficult. Traditional entertainment platforms generally rely on predefined filters, popularity rankings, and recommendation algorithms that primarily present lists of content.

However, users often have more specific requirements than these systems can easily accommodate.

For example:

- "Recommend something similar to Interstellar, but with a darker atmosphere."
- "I want a psychological thriller with a genuinely unpredictable ending."
- "Find me a movie that matches my preferences but isn't something I've already watched."
- "What happened in the latest episode I watched?"
- "Recommend a series based on the shows I've rated highly."

These requests require more than a conventional search engine.

They require a system that can:
- Understand natural-language instructions.
- Interpret user preferences and viewing history.
- Retrieve relevant entertainment information.
- Make personalised recommendations.
- Maintain conversational context.
- Perform database operations.
- Respect the user's television viewing progress to prevent spoilers.

Talking Tomatoes addresses these requirements through an LLM-powered conversational agent connected to external tools and a persistent database.

## 1.1 Project Objective

The primary objective is to design and develop an intelligent, personalised entertainment recommendation and conversational system using a tool-calling LLM architecture.

The system aims to provide a unified platform where users can discover movies and television shows, manage their entertainment libraries, receive personalised recommendations, and interact with an AI companion through natural language.

## 1.2 Core Idea

The central idea is to move beyond a traditional recommendation system.

Rather than simply matching users with movies based on predefined criteria, Talking Tomatoes uses an LLM as the reasoning and conversational layer.

The LLM can identify what information or operation is required, select an appropriate tool, receive structured results, and formulate a response.

This makes the system a:

**Hybrid LLM-Based Conversational Recommendation System**

More specifically, it can be described as an:

**LLM-Based Tool-Calling Entertainment Agent.**

---

# 2. Problem Statement

Traditional entertainment discovery systems have several limitations.

### 2.1 Limited Natural-Language Understanding

Conventional discovery interfaces usually require users to select genres, ratings, release years, or other predefined filters.

They may not adequately interpret complex requests involving multiple preferences.

### 2.2 Limited Personalisation

Popular-content recommendations do not necessarily reflect an individual's viewing behaviour, preferences, or personal ratings.

### 2.3 Lack of Conversational Interaction

Traditional recommendation interfaces generally present content without allowing users to discuss recommendations naturally or refine their requests through conversation.

### 2.4 Disconnected User Context

Viewing history, watchlists, ratings, and preferences may exist in separate parts of an application. A conversational assistant needs access to this information to provide meaningful personalised responses.

### 2.5 Television Spoilers

A general-purpose AI assistant may discuss episodes or plot developments beyond the user's current viewing progress.

An entertainment companion should understand what the user has already watched and avoid revealing information from later episodes.

### Proposed Solution

Talking Tomatoes integrates an LLM-powered agent with external entertainment APIs and a persistent database.

This allows the system to combine natural-language understanding with actual data retrieval, personalised recommendation logic, and user-specific context.

---

# 3. Technologies and Tools

The project uses Python-based technologies and external services.

| Technology | Purpose |
|---|---|
| Python | Primary programming language |
| Gemini LLM | Natural-language understanding, reasoning, and response generation |
| OpenAI-compatible API client | Communication with the Gemini API |
| Tool Calling / Function Calling | Allows the LLM to request structured operations |
| TMDB API | Movie and television metadata and discovery |
| SQLite | Persistent relational database |
| Streamlit | Interactive frontend |
| Pandas / Python data structures | Data handling where required |
| Pytest | Automated testing |
| python-dotenv | Environment-variable and API-key management |

### 3.1 Gemini LLM

Gemini acts as the language model behind the conversational agent.

Its responsibilities include:

- Understanding user messages.
- Interpreting entertainment-related requests.
- Identifying when external information is required.
- Selecting appropriate tools.
- Processing tool results.
- Generating conversational responses.
- Using available conversation and user context.

The project communicates with Gemini through its OpenAI-compatible API endpoint.

The model is used as the reasoning engine rather than as the source of all entertainment information.

### 3.2 TMDB API

The Movie Database (TMDB) provides external entertainment information.

The application uses TMDB to retrieve information such as:

- Movie details.
- Television show details.
- Movie and TV discovery results.
- Genres.
- Ratings.
- Release dates.
- Posters.
- Overviews.
- Similar entertainment titles.
- Television seasons and episodes.

This reduces reliance on the LLM's potentially outdated or hallucinated knowledge of entertainment titles.

### 3.3 SQLite

SQLite provides persistent storage for user-related information.

It allows the system to retain relevant information between conversations and application sessions.

### 3.4 Streamlit

Streamlit provides the user-facing application.

It connects the conversational agent and backend functionality to an interactive interface without requiring a separate JavaScript frontend or web API framework.

---

# 4. System Architecture

Talking Tomatoes follows a modular architecture consisting of several interconnected layers.

## 4.1 High-Level Architecture

```text
                    USER
                      |
                      v
             STREAMLIT FRONTEND
                      |
                      v
             COMPANION SERVICE
                      |
                      v
              LLM-POWERED AGENT
                  (Gemini)
                      |
             Tool Selection / Calling
                      |
                      v
                TOOL EXECUTOR
                      |
          +-----------+-----------+
          |           |           |
          v           v           v
       TMDB API   DATABASE    RECOMMENDATION
                  OPERATIONS     ENGINE
          |           |           |
          +-----------+-----------+
                      |
                      v
              STRUCTURED RESULTS
                      |
                      v
                GEMINI LLM
                      |
                      v
             NATURAL-LANGUAGE
                  RESPONSE
                      |
                      v
               STREAMLIT UI
```

## 4.2 Architectural Components

### Layer 1: Frontend

The Streamlit frontend handles:

- User interaction.
- Navigation.
- Conversation display.
- Movie and TV recommendation cards.
- Viewing library and ratings interfaces.
- Displaying retrieved entertainment information.

### Layer 2: Companion Service

The companion service acts as the connection between the frontend and the backend agent.

It manages:

- Conversation messages.
- Communication with the agent.
- Returned assistant responses.
- Retrieved media results.
- User-specific companion operations.

### Layer 3: LLM Agent

The agent is responsible for interpreting user requests and deciding which operations are necessary.

It uses Gemini to determine whether a request requires:

- A direct conversational response.
- External entertainment information.
- Database retrieval.
- A recommendation operation.
- A viewing-progress check.
- A database update.

### Layer 4: Tool Executor

The tool executor connects the LLM's tool requests to actual Python functions.

It is responsible for:

1. Identifying the requested tool.
2. Validating and processing its arguments.
3. Executing the corresponding function.
4. Returning the result to the agent.

The LLM does not directly execute Python functions or access the database. Tool execution is handled by the application's backend.

### Layer 5: External Services and Database

This layer contains:

- TMDB API integration.
- SQLite database operations.
- Personalised recommendation logic.
- Viewing-history retrieval.
- Spoiler-protection checks.

Each component has a specific responsibility, making the architecture easier to maintain and extend.

---

# 5. Core AI Concepts Used

An important part of this project is the integration of multiple AI and software-engineering concepts.

## 5.1 Large Language Models (LLMs)

A Large Language Model is a neural network trained on large amounts of text to understand and generate human language.

In Talking Tomatoes, Gemini provides the natural-language intelligence required to interact with users.

It allows users to express entertainment preferences conversationally instead of navigating rigid search forms.

For example:

**User:**
"I want something similar to Inception, but preferably a series."

The LLM interprets the request and determines that television discovery or similarity-based retrieval is required.

It can then request the appropriate tool.

## 5.2 Tool Calling / Function Calling

Tool calling allows an LLM to interact with external functions through structured requests.

Instead of generating an answer entirely from its internal knowledge, the model can request an operation from the application.

For example, the model may generate a structured request resembling:

```json
{
    "tool": "search_tv",
    "arguments": {
        "query": "Dark"
    }
}
```

The backend receives this request, executes the corresponding Python function, and returns the results.

The LLM then uses those results to formulate its response.

### Why Tool Calling Is Important

Without tool calling, an LLM may generate entertainment information from its training data, which can be outdated or inaccurate.

Tool calling allows the system to retrieve current information from external services and interact with actual application data.

It also makes it possible for the LLM to perform operations instead of merely discussing them.

## 5.3 AI Agent Architecture

A conventional chatbot primarily receives a message and generates a response.

An AI agent has an additional capability: it can select and execute tools to accomplish a task.

Talking Tomatoes follows an agent-based approach.

The general workflow is:

1. Receive the user's message.
2. Provide the model with the available tools and relevant conversation context.
3. Let the model determine whether a tool is required.
4. Execute the selected tool.
5. Return its output to the model.
6. Allow the model to interpret the result.
7. Generate the final response.

The agent uses an iterative tool-execution loop with a maximum of five iterations.

This allows the model to perform multiple related operations when necessary while limiting excessive execution.

## 5.4 Context-Aware Conversational AI

The system maintains conversation messages so the assistant can interpret follow-up requests in context.

For example:

**User:** Recommend a mystery series.

**Assistant:** Here are some mystery series.

**User:** Which one has the highest rating?

The second message depends on the previous conversation.

The assistant needs to understand what "which one" refers to rather than treating the message as an entirely independent request.

The companion service also builds a bounded conversation context window, retaining up to ten recent user turns for the model.

## 5.5 Personalised AI

The agent can use user-specific information retrieved from the database.

This includes:

- Genre preferences.
- Personal ratings.
- Viewing history.
- Library information.
- Recommendation feedback.

This allows the system to produce responses based on more than the user's current message.

## 5.6 Spoiler-Aware AI

Spoiler protection combines database-backed viewing progress with restricted information retrieval.

Instead of relying exclusively on the LLM to avoid spoilers, the backend controls which episode information can be retrieved.

This is particularly important because language models can otherwise reveal future plot information.

---

# 6. Tool System

The tool system is one of the most important components of Talking Tomatoes.

It provides the connection between the language model and the application's actual functionality.

Tools are defined using structured schemas and registered with the agent.

The tool executor maps the model's requests to Python functions.

## 6.1 Entertainment Discovery Tools

These tools allow the agent to retrieve entertainment information.

Their functionality includes:

- Searching for movies.
- Searching for television shows.
- Discovering movies using filters.
- Discovering TV shows using filters.
- Retrieving detailed movie information.
- Retrieving detailed TV information.
- Finding similar titles.

## 6.2 User Database Tools

These tools allow the agent to access user-specific information.

Their functionality includes:

- Retrieving user preferences.
- Retrieving genre preferences.
- Accessing the user's library.
- Retrieving viewing history.
- Accessing personal ratings.
- Updating ratings.
- Clearing ratings.
- Managing recommendation feedback.

## 6.3 Recommendation Tools

The recommendation functionality allows the agent to retrieve personalised recommendations.

It uses user preferences, feedback, and historical viewing information to identify relevant content.

## 6.4 Spoiler-Safe Television Tools

These tools allow the agent to retrieve television episode and season information while respecting the user's recorded viewing progress.

They include:

- Spoiler-safe episode details.
- Spoiler-safe season details.

The system does not expose unrestricted raw episode-retrieval functions to the LLM.

## 6.5 Tool Execution Workflow

```text
User Request
     |
     v
Gemini Interprets Request
     |
     v
Selects Appropriate Tool
     |
     v
Structured Tool Call
     |
     v
Tool Executor
     |
     v
Python Function Executes
     |
     v
Result Returned to Gemini
     |
     v
Final Conversational Response
```

This separation ensures that the LLM handles language and decision-making while the backend handles actual execution.

---

# 7. Personalised Recommendation System

Talking Tomatoes includes a personalised recommendation engine implemented in:

`src/tools/recommendations.py`

The recommendation system is designed to move beyond popularity-based suggestions.

It considers information about the user's entertainment preferences and behaviour.

## 7.1 Recommendation Inputs

The recommendation engine considers several types of user information.

### Genre Preferences

Users can express interest in genres such as:

- Action
- Comedy
- Drama
- Horror
- Romance
- Science Fiction
- Thriller

These preferences help identify potentially relevant content.

### Personal Ratings

The system uses personal ratings to understand how users evaluate previously watched content.

Higher-rated titles can contribute positive signals.

Lower-rated titles can contribute negative signals.

### Viewing History

Previously watched content is used to understand the user's viewing behaviour.

The system also excludes titles already present in the user's library or viewing history from recommendation results.

### Recommendation Feedback

The system supports feedback about recommendations.

Positive and negative feedback can influence subsequent recommendation results.

## 7.2 Recommendation Generation

The recommendation engine combines candidates from several sources:

1. Popular entertainment discovery.
2. Content matching liked genres.
3. Similar titles based on positively rated or positively received content.
4. Similar titles based on highly rated viewing history.

It also considers negative signals from low-rated content.

The resulting candidates are scored and ranked.

## 7.3 Recommendation Scoring

The system uses a scoring approach that considers:

- Genre preference matches.
- Positive recommendation feedback.
- Positive viewing-history signals.
- Negative viewing-history signals.
- TMDB ratings.

The resulting recommendation score is used to rank candidates.

The engine then returns the highest-ranked results within the requested limit.

**Important:** This is a personalised, rule-based recommendation approach integrated with an LLM agent. It is not a separately trained machine-learning recommendation model.

## 7.4 Movie and TV Recommendations

The recommendation engine supports both:

- Movie recommendations.
- Television recommendations.

The frontend can retrieve recommendations from both categories and combine them into a unified homepage recommendation section.

## 7.5 Recommendation Workflow

```text
User Information
      |
      v
Genre Preferences
Personal Ratings
Viewing History
Recommendation Feedback
      |
      v
Candidate Generation
      |
      v
Candidate Scoring
      |
      v
Ranking
      |
      v
Exclude Previously Seen Content
      |
      v
Personalised Recommendations
```

---

# 8. Persistent Database and User Context

Talking Tomatoes uses SQLite to maintain user-specific information.

This is essential because personalisation requires the system to retain information beyond an individual conversation.

## 8.1 Database Responsibilities

The database supports the storage and retrieval of:

- User information.
- User preferences.
- Genre preferences.
- Entertainment library entries.
- Viewing history.
- Personal ratings.
- Viewing progress.
- Recommendation feedback.

## 8.2 User Library

The application supports different library statuses:

| Status | Description |
|---|---|
| Watchlist | Content the user wants to watch |
| Watching | Content currently being watched |
| Completed | Content the user has finished |
| Dropped | Content the user has stopped watching |

Library entries also support favourite status.

## 8.3 Viewing History

Viewing history records previously watched content.

This information can be used to:

- Improve recommendation relevance.
- Avoid recommending already watched titles.
- Provide context for entertainment conversations.
- Associate personal ratings with watched titles.

## 8.4 Personal Ratings

Users can assign ratings to movies and television shows.

The system supports:

- Retrieving rated titles.
- Updating an existing rating.
- Clearing a rating.

Rating operations are associated with the user's viewing-history records.

Clearing a rating does not remove the viewing-history entry. This preserves the distinction between rating a title and having watched it.

## 8.5 Viewing Progress

For television shows, the database tracks the user's current season and episode.

The project's progress convention is:

**Current season and current episode represent the last episode the user has watched.**

This convention is important for spoiler protection.

---

# 9. Spoiler Protection System

One of the distinctive features of Talking Tomatoes is its episode-aware spoiler protection.

A normal conversational LLM may discuss plot developments beyond a user's current viewing progress.

Simply instructing a language model not to reveal spoilers is not sufficient protection.

Talking Tomatoes addresses this through backend-controlled information retrieval.

## 9.1 How It Works

The system retrieves the user's recorded television progress from the database.

It then checks whether the requested episode or season is safe to discuss.

### Example

Suppose a user has watched:

- Season 1
- Episode 5

The system treats Season 1, Episode 5 as the user's latest watched episode.

The assistant can discuss:

- Season 1, Episodes 1–5.
- Previously watched seasons.

It must not reveal information from:

- Season 1, Episode 6 onward.
- Future seasons.
- Unwatched specials.

## 9.2 Backend-Level Protection

The spoiler-protection system includes:

- User progress retrieval.
- Episode-watched checks.
- Spoiler-safe episode detail retrieval.
- Spoiler-safe season detail retrieval.

The raw unrestricted TMDB episode and season retrieval functions are not exposed to the LLM as ordinary tools.

Instead, the agent receives only the spoiler-safe versions.

This makes spoiler protection a backend enforcement mechanism rather than merely a prompt instruction.

## 9.3 Why This Matters

This approach demonstrates an important AI engineering principle:

**Critical application constraints should be enforced by the system architecture, not left entirely to the language model.**

The LLM can generate the conversation, but the backend determines which information is permitted to reach it.

---

# 10. Conversational Companion

The conversational companion is the primary interaction layer of Talking Tomatoes.

Users can communicate with the assistant naturally rather than navigating through multiple search forms.

## 10.1 Conversational Capabilities

The companion supports entertainment-related interactions such as:

- Movie discovery.
- TV show discovery.
- Similar-title searches.
- Entertainment recommendations.
- Movie and TV information retrieval.
- Questions about viewing history.
- Questions about personal ratings.
- Preference-aware suggestions.
- Spoiler-safe television discussions.

## 10.2 Contextual Conversations

The companion retains recent conversation messages.

This allows it to handle follow-up requests and maintain continuity.

For example:

```text
User:
Recommend a dark mystery movie.

Assistant:
Here are some options...

User:
Find me something similar to the second one.

Assistant:
Interprets the reference and retrieves similar titles.
```

## 10.3 Error Handling

The application includes user-friendly handling for common API and connectivity problems.

Examples include:

- API timeouts.
- Connection failures.
- Authentication errors.
- Rate-limit errors.
- Temporary service unavailability.

This prevents many external-service failures from appearing as unhandled application errors.

---

# 11. Frontend Application

Talking Tomatoes uses Streamlit to provide an interactive entertainment platform.

The frontend follows a dark, cinematic visual theme.

## 11.1 Home

The homepage acts as the central dashboard.

It includes:

- Welcome banner.
- AI companion interaction.
- Personalised recommendations.

The companion can be accessed directly from the homepage.

## 11.2 Discover

The Discover section is intended to provide a dedicated entertainment discovery experience.

## 11.3 My Watchlist

The Watchlist section is intended to provide access to saved titles that the user wants to watch.

## 11.4 My Library

The Library section is intended to organise entertainment content by viewing status.

## 11.5 Chat with AI

The dedicated conversational interface allows users to interact with the entertainment companion.

It displays conversation history and retrieved media cards.

## 11.6 My Ratings

The ratings interface allows users to view and manage their personal ratings.

## 11.7 Profile & Settings

This section is intended to provide access to user-related settings and preferences.

**Implementation status:** The homepage, AI interaction, recommendation display, chat interface, and ratings functionality have been integrated. The remaining navigation sections are part of the frontend development roadmap and should not be presented as fully implemented until their functionality is completed.

---

# 12. Project Structure

The project follows a modular Python structure.

```text
Talking-Tomatoes/
│
├── frontend/
│   ├── app.py
│   ├── config.py
│   │
│   ├── companion/
│   │   ├── service.py
│   │   ├── local_service.py
│   │   └── __init__.py
│   │
│   └── ui/
│       ├── chat.py
│       ├── cards.py
│       ├── ratings.py
│       └── __init__.py
│
├── src/
│   ├── agent/
│   │   ├── agent.py
│   │   ├── tool_executor.py
│   │   └── prompts.py
│   │
│   ├── tools/
│   │   ├── movie_discovery.py
│   │   ├── database_tools.py
│   │   ├── recommendations.py
│   │   └── tool_schemas.py
│   │
│   ├── database/
│   │   ├── schema.py
│   │   └── operations.py
│   │
│   └── services/
│       └── tmdb_client.py
│
├── tests/
│   ├── test_agent.py
│   ├── test_agent_db.py
│   ├── test_companion_ratings.py
│   ├── test_db.py
│   ├── test_movie_discovery.py
│   ├── test_recommendations.py
│   ├── test_spoiler_protection.py
│   └── test_tool_executor.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: This is a simplified overview of the main project modules, not an exhaustive listing of every repository file.*

## 12.1 Important Modules

| File | Responsibility |
|---|---|
| `src/agent/agent.py` | Main LLM agent and tool-calling loop |
| `src/agent/tool_executor.py` | Executes requested tools |
| `src/agent/prompts.py` | Agent instructions and behavioural constraints |
| `src/tools/movie_discovery.py` | Movie and television discovery |
| `src/tools/database_tools.py` | Database-backed agent tools |
| `src/tools/recommendations.py` | Personalised recommendation engine |
| `src/tools/tool_schemas.py` | Structured tool definitions |
| `src/database/schema.py` | Database schema |
| `src/database/operations.py` | Database operations |
| `src/services/tmdb_client.py` | TMDB API integration |
| `frontend/app.py` | Main Streamlit application |
| `frontend/companion/local_service.py` | Local companion service and Gemini integration |
| `frontend/ui/chat.py` | Chat interface and media display |
| `frontend/ui/cards.py` | Reusable movie and TV cards |
| `frontend/ui/ratings.py` | Ratings interface |

---

# 13. Testing and Quality Assurance

Automated testing is an important part of the project.

Pytest is used to verify individual components and their interactions.

## 13.1 Agent Testing

Tests cover:

- Agent behaviour.
- Tool selection and execution.
- Database-integrated agent operations.

## 13.2 Database Testing

Tests cover:

- Database operations.
- User-specific data isolation.
- Rating updates.
- Rating removal.
- Viewing-history behaviour.
- Input validation.

## 13.3 Recommendation Testing

Tests cover:

- Personalised recommendation generation.
- Recommendation ranking and filtering.
- User-specific recommendation behaviour.
- Exclusion of previously watched or saved titles.

## 13.4 Spoiler Protection Testing

Tests cover:

- Previously watched episodes.
- The current episode.
- Unwatched future episodes.
- Missing viewing progress.
- Future seasons.
- Special episodes.
- User-specific viewing progress.

## 13.5 Companion Testing

Tests cover:

- Companion service operations.
- Rating integration.
- Conversation-related functionality.

## 13.6 Running the Tests

Run the complete test suite from the project root:

```bash
pytest -v
```

Run a specific test module:

```bash
pytest tests/test_recommendations.py -v
```

Run spoiler-protection tests:

```bash
pytest tests/test_spoiler_protection.py -v
```

The project has passed its existing automated test suite during development. Normal conversational behaviour also requires manual verification against the live Gemini service.

---

# 14. Installation and Setup

## 14.1 Prerequisites

Before running the application, ensure that you have:

- Python installed.
- Git installed.
- A Gemini API key.
- A TMDB API credential.

## 14.2 Clone the Repository

```bash
git clone https://github.com/Fatimaaasaleem/Talking-Tomatoes.git

cd Talking-Tomatoes
```

## 14.3 Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

## 14.4 Install Dependencies

```bash
pip install -r requirements.txt
```

## 14.5 Configure Environment Variables

Create a `.env` file in the project root.

Add the API credentials using the variable names expected by the project's configuration and TMDB client.

For example:

```env
GEMINI_API_KEY=your_gemini_api_key
TMDB_API_KEY=your_tmdb_api_key
```

Do not upload API keys or other secrets to GitHub.

The actual TMDB variable name must match the one read by `src/services/tmdb_client.py`.

## 14.6 Run the Application

From the project root:

```bash
python -m streamlit run frontend/app.py
```

Streamlit will start the application and provide a local browser address.

---

# 15. Key Design Decisions

Several architectural decisions shape the system.

## 15.1 LLM Instead of Hardcoded Conversation Logic

An LLM provides flexibility when interpreting natural-language entertainment requests.

The application does not need to implement a separate hardcoded conversation path for every possible user question.

## 15.2 Tool Calling Instead of Unrestricted LLM Responses

The LLM does not independently invent database results or retrieve external API information.

It requests structured operations through registered tools.

This separates language understanding from application execution.

## 15.3 Persistent Database Instead of Temporary Conversation Context

Conversation history alone is insufficient for long-term personalisation.

The database stores user preferences, ratings, library entries, and viewing progress independently of the current conversation.

## 15.4 Backend-Enforced Spoiler Protection

Spoiler restrictions are implemented through controlled data retrieval rather than relying exclusively on the model's instructions.

## 15.5 Modular Architecture

The agent, tools, database, external API integration, companion service, and frontend are separated into different modules.

This makes individual components easier to test, maintain, and extend.

## 15.6 Streamlit for Frontend Development

Streamlit allows the project to remain primarily Python-based.

It also provides a practical way to integrate the conversational agent and backend services without introducing an unnecessary frontend framework.

---

# 16. Current Implementation Status

The project has progressed through several development phases.

| Phase | Description | Status |
|---|---|---|
| 1 | Agent Fundamentals | Completed |
| 2 | TMDB Integration and Discovery | Completed |
| 3 | Database and Persistent User Context | Completed |
| 4 | Personalisation and Recommendations | Completed |
| 5 | Spoiler-Aware TV Companion | Completed |
| 6 | Frontend Integration and Refinement | In Progress |
| 7 | Final Testing, Security and Deployment | Pending |

### Completed Functionality

- Gemini-powered conversational agent.
- Tool-calling architecture.
- Structured tool schemas.
- Tool execution system.
- TMDB movie and TV discovery.
- Movie and TV detail retrieval.
- Similar-title discovery.
- SQLite database integration.
- Persistent user context.
- User preferences and genre preferences.
- Viewing history.
- User library statuses.
- Personal ratings.
- Rating updates and clearing.
- Personalised movie recommendations.
- Personalised TV recommendations.
- Recommendation feedback integration.
- Previously watched content exclusion.
- Spoiler-safe episode retrieval.
- Spoiler-safe season retrieval.
- Streamlit homepage.
- Homepage AI interaction.
- Chat interface.
- Reusable media cards.
- Homepage recommendation display.
- Ratings interface.

### Remaining Development Work

- Complete Discover page.
- Complete My Watchlist page.
- Complete My Library page.
- Complete Profile & Settings page.
- Add remaining homepage sections.
- Improve responsive behaviour.
- Complete final end-to-end testing.
- Review deployment configuration.
- Perform final security checks.

---

# 17. Limitations

Although Talking Tomatoes combines several AI and software-engineering concepts, some limitations remain.

### Dependence on External Services

The application relies on Gemini and TMDB.

API downtime, rate limits, authentication problems, and network failures can affect functionality.

### LLM Response Reliability

LLMs can misunderstand ambiguous requests or generate inaccurate conversational explanations.

Tool calling reduces reliance on generated factual information but does not eliminate all model-related errors.

### Recommendation Scope

The current recommendation engine uses preference signals, viewing history, feedback, similarity, and TMDB ratings.

It is not a deep-learning recommendation model trained on a large user-item interaction dataset.

### User Context

Personalisation depends on the availability and quality of information stored in the user's database records.

Limited viewing history or preferences may produce less personalised recommendations.

### Frontend Completion

Some navigation sections and planned homepage features are not yet fully implemented.

### Live API Verification

Automated tests can validate backend logic, but live conversational behaviour and external API integration also require manual testing.

---

# 18. Future Enhancements

There are several ways the system could be extended.

## 18.1 Improved Recommendation Intelligence

Potential improvements include:

- More advanced hybrid recommendation techniques.
- User-item interaction modelling.
- Collaborative filtering.
- Content-based recommendation improvements.
- Recommendation explanations.
- More sophisticated feedback processing.

## 18.2 Improved Conversational Memory

The system could maintain longer-term conversational preferences and structured entertainment interests.

This would allow the assistant to recognise patterns across multiple sessions.

## 18.3 Expanded Entertainment Categories

The platform could eventually support:

- Books.
- Music.
- Documentaries.
- Anime.
- Podcasts.

## 18.4 Enhanced User Profiles

Additional profile functionality could include:

- Custom genre preferences.
- Personal recommendation settings.
- Viewing statistics.
- Favourite categories.
- Personal entertainment summaries.

## 18.5 Improved Recommendation Explanations

The assistant could explain why a particular title was recommended by referencing:

- Matching genres.
- Similarity to highly rated titles.
- Previous positive feedback.
- User viewing preferences.

## 18.6 Deployment

The application could be deployed as a publicly accessible web application with appropriate environment configuration, database persistence, and security controls.

---

# 19. Project Significance

Talking Tomatoes demonstrates how a general-purpose Large Language Model can be integrated with external services, application tools, and persistent data to create a specialised conversational system.

Its significance lies in the combination of several concepts:

1. **Conversational AI:** Users interact with the application using natural language.
2. **LLM-Based Agents:** The model can select and invoke tools to perform tasks.
3. **Function Calling:** Structured requests connect language-model reasoning to executable application functionality.
4. **Personalised Recommendation Systems:** User preferences and behaviour influence content discovery.
5. **Persistent Context:** Database-backed information enables continuity across sessions.
6. **Context-Aware Retrieval:** The system uses user-specific information when retrieving entertainment data.
7. **Safety-Constrained Retrieval:** Backend spoiler protection limits access to future episode information.

Rather than building another chatbot that only generates text, the project demonstrates how an LLM can act as the reasoning interface for a functional software system.

---

# 20. Conclusion

Talking Tomatoes explores the integration of Large Language Models with traditional software systems to create a more intelligent and personalised entertainment experience.

By combining Gemini, tool calling, TMDB, SQLite, and a personalised recommendation engine, the system allows users to discover and discuss entertainment through natural conversation.

Its agent-based architecture enables the LLM to interact with real application functionality rather than relying solely on its internal knowledge.

The addition of persistent user context and backend-enforced spoiler protection further demonstrates how an LLM can be integrated into a specialised application with meaningful constraints.

Ultimately, Talking Tomatoes represents an implementation of an:

**LLM-Based Tool-Calling Entertainment Agent with Personalised Recommendation Capabilities.**

---

## Project Information

**Project Name:** Talking Tomatoes

**Technical Classification:** LLM-Based Tool-Calling Entertainment Agent

**Project Category:** Conversational AI / Intelligent Recommendation Systems

**Primary Language:** Python

**LLM:** Gemini

**External Data Source:** TMDB

**Database:** SQLite

**Frontend:** Streamlit

**Testing Framework:** Pytest

**Repository:** https://github.com/Fatimaaasaleem/Talking-Tomatoes

**Developer:** Fatima Saleem