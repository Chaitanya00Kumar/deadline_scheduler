# Slate - The Task Scheduler

The purpose of this project is to build a simple, kinda student focused deadline scheduler. Simple calendar apps just create events and do not actively display you whats important,
what is to be done for the day. This project is to help you with that.

The current rough idea is that the person provides their list of tasks/assignments/activity to an llm, which then breaks this down into smaller tasks and estimates amount of time
required for each. Then a program takes in your the period of time you work everyday, your tasks, nests them in these work blocks and displays your daily work.

### Features
- AI-powered task decomposition: Breaks larger assignments and responsibilities into smaller, manageable subtasks and estimates their required time.
- Automated scheduling.
- Deadline and overflow management: Keeps track of unfinished tasks and highlights scheduling conflicts and overdue work.
- Customisable workblocks: Allows users to define their available working hours and recurring schedules.
- Reduced planning overhead.
- Open source: Free to use, modify, and contribute to.

### Tech Stack
- Language: Python
- Database: SQLite
- AI Integration: Groq API (LLM-powered task decomposition)
- Terminal User Interface: Textual

### Progress
### Completed
- [x] Core scheduling algorithm
- [x] Database integration
- [x] AI-powered task decomposition and time estimation
- [x] Task and deadline management
- [x] Customisable recurring workblocks
- [x] Terminal User Interface (TUI)

### Planned
- [ ] **Blackout Times:** Account for periods when users are unavailable.
- [ ] **Adaptive Time Estimation:** Use real task completion data to improve future estimates.
- [ ] **Dynamic Rescheduling:** Adapt schedules to unfinished tasks, changing deadlines, and availability.
- [ ] **Improved AI Decomposition:** Improve task breakdowns and estimation accuracy.
- [ ] **Scheduling Improvements:** Refine task distribution and workload balancing.

## Demo

![Slate Demo](assets/example.gif)
