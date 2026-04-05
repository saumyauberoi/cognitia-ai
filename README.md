# Cognitia.ai 🧠
**Adaptive Intelligent Multi-Agent Study Planner with Dynamic Replanning and Heuristic Optimization**

Cognitia.ai is a production-level, AI-driven study scheduling platform designed to mathematically combat the non-deterministic nature of human learning. Expanding far beyond traditional rule-based calendars, Cognitia employs a blend of foundational AI approaches—specifically **A* Search**, **Constraint Satisfaction Problem (CSP)** formulation, and **Reinforcement Learning** mechanics—to dynamically adapt study loads under extreme constraint variability.

---

## 🔥 Key Intelligence Features

### 1. Hybrid A* Heuristic Search
Cognitia calculates optimal study day sequences using a robust **A*** search algorithm. The heuristic cost function `$f(n) = g(n) + h(n)$` balances absolute deadlines with remaining workload urgencies, guaranteeing the most efficient path toward completing tasks without incurring penalty thresholds.

### 2. Multi-Agent & Backtracking CSP Architecture
Within each discovered day, a **Constraint Satisfaction Problem (CSP)** allocates the exact hourly blocks. The variables (hour slots) and domains (study subjects) are dynamically constrained by a **Minimum Remaining Values (MRV)** heuristic to respect absolute daily bandwidth. Specialized **Multi-Agent logic** calculates node costs:
- **Deadline Agent:** Penalizes paths that approach strict due dates.
- **Difficulty Agent:** Scales block fragmentation against task difficulty weightings.
- **Burnout Agent:** Prevents structural psychological collapse by forcefully injecting "DEEP REST" days if excessive high-difficulty cognitive loads are continually scheduled.

### 3. Adaptive Reinforcement Loop
Actual studying is non-deterministic. Cognitia features a **Feedback Loop Platform** where users input their actual completion time vs. estimated time. Inspired by **Reinforcement Learning**, the backend tracks a moving average of performance ratios to adjust hidden "Difficulty Multipliers," forcing the AI to provision more breathing room for a subject a user historically struggles with.

### 4. Stochastic Chaos Simulator
To empirically prove the robustness of the replanning architecture, the dashboard features a **Chaos Injector**. Triggering this fires pseudo-random entropy into the backend state—such as magically bringing a deadline forward or forcibly halving maximum study hours to simulate illness. The A* engine instantly recalculates to accommodate the sudden constraint violations.

### 5. Explainable AI (XAI)
A true intelligent system must be transparent. Every daily chunk rendered in the frontend generates a direct **XAI Log**—printing the exact float matrices (Urgency, Difficulty, Overrides) evaluated by the agents at the microsecond of assignment so users can trust the generated path.

### 6. Premium Monolithic Dashboard
Operating entirely on Vanilla JavaScript with zero bloated frontend frameworks, the dashboard presents a high-scale, striking aesthetic (combining beige, taupe, deep espresso) utilizing `Chart.js` for realtime performance and allocation tracking, alongside Chronotype Mapping (Early Bird vs Night Owl).

---

## 🛠️ Technology Stack
*   **Backend Strategy:** Python 3, FastAPI, Pydantic, Uvicorn
*   **Frontend Strategy:** HTML5, CSS3 Variables, Vanilla JavaScript, Chart.js

---

## 🚀 How to Run Locally

### 1. Clone & Setup
Clone the repository to your local machine and navigate into the `study_planner` directory.

### 2. Startup the Backend Engine
Ensure you have Python installed. The server binds tightly to `uvicorn` and FastAPI parameters. Run the server dynamically directly from the folder:
```bash
python -m uvicorn main:app --port 8000 --reload
```

### 3. Launch the Client
Once the server displays `Application startup complete`, pop open your browser and navigate perfectly to:
```
http://localhost:8000/
```

### 4. Experience the AI
1. Input your active **Chronotype** and **Max Daily Hours**
2. **Load Demo Tasks** (or enter a custom set)
3. Click **Start AI Planning** to initialize the backend A* tree sequence
4. Enter **Chaos Mode** and watch the system instantly mutate and salvage the schedule around volatile entropy!

---
*Developed for advanced AI study routing and performance analytics capabilities.*
