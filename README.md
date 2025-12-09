# Agent Workflow Engine

A clean, modular Python backend for defining and running agent workflows with state management, conditional branching, and loops.

## Features
- **Node-Based Architecture:** Python functions act as nodes modifying a shared state.
- **Conditional Logic:** Supports branching based on state values.
- **Looping:** Supports cycles (e.g., improve -> detect -> improve) with safety limits.
- **FastAPI Interface:** REST API for triggering workflows.

## How to Run
1. Install dependencies: `pip install fastapi uvicorn pydantic`
2. Run server: `uvicorn main:app --reload`
3. Access Docs: Open `http://localhost:8000/docs`

## Example Workflow: Code Review
A pre-loaded "code-review-v1" graph:
1. Extracts function data.
2. Checks complexity.
3. Detects issues (simulated).
4. Loops into "Improvement" phase if issues exist.
5. Ends when quality passes.