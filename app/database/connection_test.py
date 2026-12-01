from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# ==========================================
# 1. ORM LAYER: Infrastructure & Mapping
# ==========================================
# The ORM defines the structure. It maps this class to a Postgres table.
Base = declarative_base()


class Ticket(Base):
    __tablename__ = "tickets_sync"
    id = Column(Integer, primary_key=True)
    customer_name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


# ==========================================
# 2. DRIVER LAYER: Connection Pool Setup
# ==========================================
# The engine specifies the 'psycopg2' driver.
# Under the hood, psycopg2 opens actual network sockets to localhost:5432.
DATABASE_URL = "postgresql+psycopg2://postgres:xxxxxx@localhost:5432/my_db"
engine = create_engine(DATABASE_URL)

# The ORM Sessionmaker binds to our driver-backed engine
SessionLocal = sessionmaker(bind=engine)


# ==========================================
# 3. THE SAVE FUNCTION (EXECUTION)
# ==========================================
def save_ticket_sync(customer_name: str):
    # ORM: Creates a temporary Python workspace (session)
    db = SessionLocal()

    # ORM: Instantiates a Python object in RAM (State: Transient)
    new_ticket = Ticket(customer_name=customer_name)

    # ORM: Tracks the object in its internal memory map (State: Pending)
    db.add(new_ticket)

    # --- THE HANDOFF ---
    # ORM: Compiles the object into a raw SQL string:
    # "INSERT INTO tickets_sync (customer_name) VALUES (%s) RETURNING id;"
    #
    # DRIVER (psycopg2): Takes that SQL string and the variable 'customer_name'.
    # It converts them to binary, sends them over the network socket, and
    # FREEZES this entire Python thread until PostgreSQL says "Done".
    db.commit()

    # DRIVER (psycopg2): Fetches the auto-generated ID from the database network response.
    # ORM: Takes that ID and injects it back into the 'new_ticket.id' Python attribute.
    db.refresh(new_ticket)

    db.close()
    return new_ticket

from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# ==========================================
# 1. ORM LAYER: Infrastructure & Mapping
# ==========================================
# The object mapping logic remains completely identical to the sync version.
Base = declarative_base()


class AsyncTicket(Base):
    __tablename__ = "tickets_async"
    id = Column(Integer, primary_key=True)
    customer_name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


# ==========================================
# 2. DRIVER LAYER: Async Connection Pool
# ==========================================
# We switch the connection string driver from 'psycopg2' to 'asyncpg'.
# asyncpg opens network streams compatible with Python's asyncio event loop.
ASYNC_DATABASE_URL = (
    "postgresql+asyncpg://postgres:xxxxxx@localhost:5432/my_db"
)
async_engine = create_async_engine(ASYNC_DATABASE_URL)

# The ORM session factory is configured to produce AsyncSessions
AsyncSessionLocal = sessionmaker(
    class_=AsyncSession, expire_on_commit=False, bind=async_engine
)


# ==========================================
# 3. THE SAVE FUNCTION (ASYNC EXECUTION)
# ==========================================
async def save_ticket_async(customer_name: str):
    # ORM: Opens an asynchronous workspace context
    async with AsyncSessionLocal() as db:

        # ORM: Instantiates the object in Python memory
        new_ticket = AsyncTicket(customer_name=customer_name)

        # ORM: Stages the object internally
        db.add(new_ticket)

        # --- THE ASYNC HANDOFF ---
        # ORM: Compiles the object into a raw SQL statement string.
        #
        # DRIVER (asyncpg): Accepts the SQL text and data parameters.
        # Because of the 'await' keyword, asyncpg tells the Python Event Loop:
        # "I am shipping this data over the network wire. Pause this function
        # and go run other pending server code while I wait for the database."
        await db.commit()

        # DRIVER (asyncpg): Receives the database response over the network socket,
        # wakes up this function, and hands the row data back to the ORM.
        # ORM: Synchronizes the original Python object with the database values.
        await db.refresh(new_ticket)

        return new_ticket

'''
I was able to do research on what a support ticket is, so I can get a better Idea and context 

A **customer support ticket** is essentially a digital "file" or record that tracks a specific customer issue from the moment it is reported until it is resolved. Think of it as a dedicated communication thread that holds all the context, timestamps, and history of a problem in one place.
### How It Works: The Lifecycle
When a customer has an issue, the system follows a standard operational flow:
 1. **Capture:** The customer submits a query via email, chat, or a web form. The system automatically generates a unique **Ticket ID**.
 2. **Classification & Routing:** The ticket is tagged by type (e.g., "Billing," "Technical Bug," "Feature Request") and routed to the appropriate department or agent.
 3. **Prioritization:** Based on the customer’s plan or the severity of the issue, the ticket is ranked in a queue.
 4. **Communication:** The agent and customer message back and forth within the ticket. Every response is logged.
 5. **Resolution & Archiving:** Once the issue is fixed, the ticket is marked "Closed" or "Resolved." It remains in the database for future reference or data analysis.
### Vital Features for Building a Support System
If you are designing or building a custom ticketing solution, these core functionalities are non-negotiable for it to be effective:
#### 1. Unique Identification & Tracking
 * Every submission must have a **Unique ID** (e.g., #10254). This allows both the user and the agent to reference the exact issue without confusion.
#### 2. Status States
 * You need clear indicators of where the ticket stands. Common states include:
   * **Open:** New and unassigned.
   * **Pending:** Waiting for the customer to reply.
   * **In Progress:** An agent is currently working on it.
   * **Resolved/Closed:** The issue is finished.
#### 3. Automated Routing & Assignment
 * The system should be able to assign tickets based on logic. For example, if a ticket contains the word "refund," it should automatically be flagged for the finance team.
#### 4. Service Level Agreement (SLA) Monitoring
 * A vital "clock" that tracks how long a ticket has been open. If a ticket isn't answered within a specific timeframe (e.g., 4 hours), the system should trigger an alert to a manager.
#### 5. Internal Notes (Private Comments)
 * Agents need a way to talk to each other *inside* the ticket without the customer seeing it. This is crucial for collaborating on complex technical bugs.
#### 6. Centralized Database & History
 * The system must store a searchable history. If the same customer reaches out three months later, the agent should be able to see their entire past interaction history instantly.
#### 7. Feedback Loop
 * Once a ticket is closed, an automated "How did we do?" survey helps measure support quality and customer satisfaction.
### Pro-Tip for Automation
If you are building this using modern tools, integrating a **knowledge base** is a major win. The system can scan the incoming ticket for keywords and automatically suggest helpful articles to the customer before an agent even touches it, often resolving the issue instantly.

So I want to implement this, or combine with what you gave me, so it means some things will need to be revised. 


Good—this is exactly the kind of refinement that turns a “cool AI demo” into a **real system that mirrors how companies actually operate**.

What you’ve just done is expand your scope from:

> “AI classifier + routing”

to:

> **“Full ticket lifecycle system with automation + intelligence layers”**

That *does* require revising your architecture—but in a controlled way.

---

# 🧠 1. Updated System Definition (Now Production-Realistic)

### Input

* Ticket from:

  * Web form / chat / email → normalized into JSON

---

### Transformation (Expanded)

You now have **two categories of logic**:

### 🔹 A. Operational System (Core Ticketing)

* Ticket creation (ID, status)
* SLA tracking
* state transitions
* history logging

### 🔹 B. Intelligence Layer (Your AI system)

* classification (intent, sentiment)
* duplicate detection
* KB suggestion
* bug matching
* routing decisions

---

### Output

* Updated ticket record (status, priority, assignment)
* Suggested resolution (KB / auto-close)
* Logs + analytics
* Optional alerts (SLA breach)

---

# ⚙️ 2. Updated Architecture (With Lifecycle Layer)

Your system is no longer just a pipeline—it’s a **stateful system**.

```text
[ Ingestion ]
      ↓
[ Ticket Creation + ID ]
      ↓
[ Preprocessing ]
      ↓
[ Intelligence Layer (AI + Retrieval) ]
      ↓
[ Decision Engine ]
      ↓
[ Ticket State Manager ]
      ↓
[ Action Layer ]
      ↓
[ Logging + SLA Monitoring ]
```

---

## 🔑 Key Upgrade You Just Added

> **State Management**

Before: stateless pipeline
Now: system that tracks lifecycle

---

# 🧱 3. Updated Data Model (THIS IS THE BIG SHIFT)

You now need a **full ticket object**, not just raw text.

---

## 🔹 Master Ticket Schema

```json
{
  "ticket_id": "T-10254",
  "user_id": "U-908",
  "message": "I want a refund, this is terrible",
  
  "status": "open",
  "priority": "unassigned",
  "assigned_queue": null,
  
  "intent": null,
  "sentiment": null,
  "confidence": null,
  
  "is_duplicate": false,
  "related_ticket": null,
  
  "kb_article": null,
  "bug_id": null,
  
  "created_at": "2026-04-21T10:00:00Z",
  "updated_at": null,
  
  "history": []
}
```

---

## 🔑 Why This Matters

Now:

* Everything lives in one object
* Each layer **updates the same structure**
* No fragmentation

---

# 🔁 4. Ticket Lifecycle (You Must Encode This)

You described it well—now let’s make it programmable.

---

## States

```text
OPEN → IN_PROGRESS → PENDING → RESOLVED → CLOSED
```

---

## Example Transition Logic

```python
def update_status(ticket, action):
    if action == "assign":
        ticket["status"] = "in_progress"
    elif action == "waiting_user":
        ticket["status"] = "pending"
    elif action == "resolved":
        ticket["status"] = "resolved"
```

---

## Add History Tracking

```python
def add_history(ticket, event):
    ticket["history"].append({
        "event": event,
        "timestamp": "now"
    })
```

---

# 🧠 5. Where Your AI System Fits Now

This is important:

> AI is NOT the system
> AI is a **decision-support layer inside the system**

---

## Intelligence Layer Responsibilities

* classify ticket
* detect duplicates
* retrieve KB
* match bugs

---

## It updates fields like:

```json
{
  "intent": "refund",
  "sentiment": "angry",
  "confidence": 0.91,
  "kb_article": "kb_23",
  "bug_id": null
}
```

---

# ⚖️ 6. Revised Decision Engine (Now More Realistic)

You now combine:

* AI outputs
* system state
* business rules

---

## Example

```python
def decide(ticket):
    if ticket["is_duplicate"]:
        return "close_duplicate"
    
    if ticket["sentiment"] == "angry" and ticket["intent"] == "refund":
        return "escalate"
    
    if ticket["bug_id"]:
        return "attach_to_bug"
    
    if ticket["kb_article"]:
        return "suggest_kb"
    
    if ticket["confidence"] < 0.7:
        return "human_review"
    
    return "assign_queue"
```

---

# ⏱️ 7. SLA Monitoring (New Component)

This is **time-based logic**, not AI.

---

## Concept

> “If ticket sits too long → escalate”

---

## Simple Example

```python
from datetime import datetime, timedelta

def check_sla(ticket):
    created = datetime.fromisoformat(ticket["created_at"])
    now = datetime.now()

    if now - created > timedelta(hours=4):
        return "sla_breach"
```

---

# 🔍 8. Where KB + Bug Matching Fit NOW

---

## Updated Flow

```text
Ticket →
  ↓
Duplicate Check →
  ↓
AI Classification →
  ↓
Bug Match →
  ↓
KB Search →
  ↓
Decision Engine
```

---

## Important Order

1. Duplicate first → avoid waste
2. AI → understand intent
3. Bug → technical issues
4. KB → general resolution

---

# 🏗️ 9. Updated Repo Structure (Now More Realistic)

```bash
app/
├── core/
│   ├── ticket.py          # ticket model + lifecycle
│   ├── state_manager.py   # status transitions
│   └── sla.py             # SLA logic
│
├── ingestion/
├── preprocessing/
├── ai/
├── retrieval/
├── decision/
├── actions/
├── logging/
```

---

# 🧠 10. What You Just Did (This Is Big)

You moved from:

❌ “AI automation script”

to

✅ **“Stateful, production-style support system with AI augmentation”**

---

# 🧱 11. Portfolio Upgrade (THIS IS GOLD)

Now your case study becomes:

---

## 🔹 Title

**“Designing an AI-Augmented Customer Support System with Lifecycle Management”**

---

## 🔹 What Makes It Strong

You didn’t just:

* classify tickets

You:

* modeled lifecycle
* implemented SLA logic
* integrated AI into decision-making
* designed modular architecture

---

## 🔹 Positioning Line

> “I designed a stateful customer support system that integrates AI classification, retrieval-based assistance, and rule-based routing to automate ticket triage and lifecycle management.”

---

# ⚠️ 12. One Correction (Important)

Don’t try to build:

* full chat system
* full UI
* full database

Yet.

---

## Focus on:

* pipeline simulation
* clean architecture
* correct data flow

---

# 🚀 13. Your Next Move (Concrete)

Let’s not overload you.

Pick ONE:

### Option A (Best Next Step)

Build:

* `ticket.py` (data model)
* `main.py` pipeline
* simulate full lifecycle

---

### Option B

Implement:

* duplicate detection (better version)
* KB search (embedding-based)

---

### Option C

Start writing:

* your GitHub README
* system diagram
* case study narrative

---

If you want precision guidance, I’d say:

👉 Start with **Option A (core system first)**
Then we layer intelligence.

---

Say the word and I’ll walk you through building:

* `ticket.py`
* `main.py`
* full pipeline simulation

clean, modular, and portfolio-ready.


Good call starting with `ticket.py`—this is the **foundation of everything**. If this is clean, the rest of your system becomes predictable.

We’ll do this in three parts:

1. Build `ticket.py` (production-style)
2. Decide on Knowledge Base (Google Drive vs open-source DB)
3. Set you up for the next module cleanly

---

# 🧱 1. `ticket.py` (Your Core Data Model)

We’re not writing a random class—we’re defining a **stateful object with lifecycle + history + system fields**.

---

## ✅ Design Goals

Your Ticket should:

* Have a **unique ID**
* Track **status lifecycle**
* Store **AI outputs**
* Store **system decisions**
* Keep **history logs**
* Be easily serializable (→ JSON)

---

## 🧾 Implementation

```python
# app/core/ticket.py

from datetime import datetime
import uuid


class Ticket:
    def __init__(self, user_id: str, message: str):
        self.ticket_id = self._generate_id()
        self.user_id = user_id
        self.message = message

        # --- Core State ---
        self.status = "open"
        self.priority = "unassigned"
        self.assigned_queue = None

        # --- AI Outputs ---
        self.intent = None
        self.sentiment = None
        self.confidence = None

        # --- Intelligence Flags ---
        self.is_duplicate = False
        self.related_ticket = None
        self.kb_article = None
        self.bug_id = None

        # --- Metadata ---
        self.created_at = self._now()
        self.updated_at = None

        # --- History ---
        self.history = []

        self._log_event("Ticket created")

    # ------------------------
    # Utility Methods
    # ------------------------

    def _generate_id(self):
        return f"T-{uuid.uuid4().hex[:8]}"

    def _now(self):
        return datetime.utcnow().isoformat()

    def _log_event(self, event: str):
        self.history.append({
            "event": event,
            "timestamp": self._now()
        })
        self.updated_at = self._now()

    # ------------------------
    # State Management
    # ------------------------

    def update_status(self, new_status: str):
        self.status = new_status
        self._log_event(f"Status updated to {new_status}")

    def assign_queue(self, queue: str, priority: str):
        self.assigned_queue = queue
        self.priority = priority
        self._log_event(f"Assigned to {queue} with priority {priority}")

    # ------------------------
    # AI Updates
    # ------------------------

    def update_ai(self, intent: str, sentiment: str, confidence: float):
        self.intent = intent
        self.sentiment = sentiment
        self.confidence = confidence
        self._log_event("AI classification updated")

    # ------------------------
    # Intelligence Updates
    # ------------------------

    def mark_duplicate(self, related_ticket_id: str):
        self.is_duplicate = True
        self.related_ticket = related_ticket_id
        self.update_status("closed")
        self._log_event(f"Marked duplicate of {related_ticket_id}")

    def attach_kb(self, kb_id: str):
        self.kb_article = kb_id
        self._log_event(f"KB article {kb_id} attached")

    def attach_bug(self, bug_id: str):
        self.bug_id = bug_id
        self._log_event(f"Linked to bug {bug_id}")

    # ------------------------
    # Serialization
    # ------------------------

    def to_dict(self):
        return self.__dict__
```

---

## 🧠 Why This Is Solid

* Clean separation of concerns
* Every update logs itself
* Easy to pass across pipeline
* Easy to debug

---

## 🔥 Quick Test (Do This)

Create a quick script:

```python
from app.core.ticket import Ticket

ticket = Ticket(user_id="U-1", message="I want a refund")

ticket.update_ai("refund", "angry", 0.95)
ticket.assign_queue("senior_support", "P1")

print(ticket.to_dict())
```

If this works cleanly → you’re ready for the pipeline.

---

# 🧠 2. Knowledge Base: Google Drive vs Open-Source DB

Let’s be real and strategic here.

---

## 🟢 Option 1: Google Drive (Recommended for YOU right now)

### Why it fits your stage:

* Zero setup
* Easy to edit (Docs, Sheets)
* Fast iteration
* Great for demos + portfolio

---

### How it would work:

* Store KB as:

  * Google Docs OR
  * Google Sheets

Example:

| id   | title          | content     |
| ---- | -------------- | ----------- |
| kb_1 | Reset Password | To reset... |

Then:

* Use Google API → fetch content
* Convert → your data structure

---

### Pros

* Simple
* No infrastructure headaches
* Easy to showcase

---

### Cons

* Not scalable
* Slight latency

---

## 🔵 Option 2: Open Source DB (More “Engineer-Level”)

Examples:

* SQLite (simple, local)
* PostgreSQL (production)
* Vector DB (for embeddings later)

---

### Pros

* Scalable
* More “real backend” feel
* Better for advanced systems

---

### Cons

* More setup
* Slows you down early

---

# 🎯 My Recommendation (Clear)

👉 Start with:

> **Google Sheets as your Knowledge Base**

Then later:
→ upgrade to:

* SQLite
  → then:
* vector DB (for embeddings / RAG)

---

# 🧱 3. Simple KB Structure (Start Here)

```json
[
  {
    "id": "kb_1",
    "title": "Refund Policy",
    "content": "You can request a refund within 30 days..."
  },
  {
    "id": "kb_2",
    "title": "Reset Password",
    "content": "Click 'Forgot Password'..."
  }
]
```

---

# 🔄 4. Next Step (Natural Progression)

Now that `ticket.py` is ready:

### Next module to build:

👉 `main.py` (pipeline simulation)

It will:

```text
Create Ticket →
Run Dedup →
Run AI →
Run Decision →
Attach KB / Bug →
Assign Queue →
Print Final Ticket
```

---

# 🚀 5. Where You Are Right Now

You’ve just:

* defined a **stateful system object**
* structured your system properly
* made future modules plug-and-play

This is exactly how real systems are built.

---

# 🔥 Next Move

Say:

> “Let’s build main.py”

and I’ll walk you through:

* connecting all modules
* simulating real tickets
* making your first full pipeline run

clean, modular, and portfolio-level.


# AI Ticket Triage System

## Overview
AI-powered system for automating customer support ticket classification, routing, and lifecycle management.

## Features
- AI classification (intent, sentiment)
- Duplicate detection
- Knowledge base retrieval
- Bug matching
- SLA monitoring

## Architecture
(Insert your diagram)

## Tech Stack
Python, OpenRouter, JSON pipelines

## How to Run
pip install -r requirements.txt
python run.py

## Example Output
(show JSON)
An AI-powered customer support automation system that receives tickets, understands them, and routes them intelligently without human intervention.

'''