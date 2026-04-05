# cognitia.ai 
**Adaptive Intelligent Multi-Agent Study Planner with Dynamic Replanning and Heuristic Optimization**

Cognitia.ai is a production-level, AI-driven study scheduling platform designed to mathematically combat the non-deterministic nature of human learning. Expanding far beyond traditional rule-based calendars, Cognitia employs a blend of foundational AI approaches—specifically **A* Search**, **Constraint Satisfaction Problem (CSP)** formulation, and **Reinforcement Learning** mechanics—to dynamically adapt study loads under extreme constraint variability.

---

## key intelligence features

### 1. hybrid A* heuristic search
cognitia calculates optimal study day sequences using a robust **A*** search algorithm. the heuristic cost function `$f(n) = g(n) + h(n)$` balances absolute deadlines with remaining workload urgencies, guaranteeing the most efficient path toward completing tasks without incurring penalty thresholds.

### 2. multi-agent & backtracking CSP architecture
within each discovered day, a **constraint satisfaction problem (CSP)** allocates the exact hourly blocks. the variables (hour slots) and domains (study subjects) are dynamically constrained by a **minimum remaining values (MRV)** heuristic to respect absolute daily bandwidth. Specialized **multi-agent logic** calculates node costs:
- **deadline agent:** penalizes paths that approach strict due dates.
- **difficulty agent:** scales block fragmentation against task difficulty weightings.
- **burnout agent:** Prevents structural psychological collapse by forcefully injecting "DEEP REST" days if excessive high-difficulty cognitive loads are continually scheduled.

### 3. adaptive reinforcement loop
actual studying is non-deterministic. cognitia features a **feedback loop platform** where users input their actual completion time vs. estimated time. inspired by **reinforcement learning**, the backend tracks a moving average of performance ratios to adjust hidden "difficulty multipliers," forcing the AI to provision more breathing room for a subject a user historically struggles with.

### 4. stochastic chaos simulator
to empirically prove the robustness of the replanning architecture, the dashboard features a **chaos injector**. triggering this fires pseudo-random entropy into the backend state—such as magically bringing a deadline forward or forcibly halving maximum study hours to simulate illness. the A* engine instantly recalculates to accommodate the sudden constraint violations.

### 5. explainable AI (XAI)
a true intelligent system must be transparent. every daily chunk rendered in the frontend generates a direct **XAI Log**—printing the exact float matrices (urgency, difficulty, overrides) evaluated by the agents at the microsecond of assignment so users can trust the generated path.

### 6. premium monolithic dashboard
operating entirely on vanilla javascript with zero bloated frontend frameworks, the dashboard presents a high-scale, striking aesthetic (combining beige, taupe, deep espresso) utilizing `chart.js` for realtime performance and allocation tracking, alongside chronotype mapping (early bird vs night owl).

---

## technology stack
*   **backend strategy:** python 3, fastAPI, pydantic, uvicorn
*   **frontend strategy:** html5, css3 variables, vanilla javascript, chart.js

---

## how to run locally

### 1. clone & setup
clone the repository to your local machine and navigate into the `study_planner` directory.

### 2. startup the backend engine
ensure you have python installed. the server binds tightly to `uvicorn` and fastAPI parameters. run the server dynamically directly from the folder:
```bash
python -m uvicorn main:app --port 8000 --reload
```

### 3. launch the client
once the server displays `application startup complete`, pop open your browser and navigate perfectly to:
```
http://localhost:8000/
```

### 4. experience the AI
1. input your active **chronotype** and **max daily hours**
2. **load demo tasks** (or enter a custom set)
3. click **start AI planning** to initialize the backend A* tree sequence
4. enter **chaos mode** and watch the system instantly mutate and salvage the schedule around volatile entropy :p

