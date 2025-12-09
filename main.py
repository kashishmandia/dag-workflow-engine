import uuid
from fastapi import FastAPI, HTTPException
from typing import Dict, Any
from engine import WorkflowEngine
from tools import tool_registry
import schemas

app = FastAPI(title="Tredence Agent Engine")

# In-memory storage
graphs_db = {} 
runs_db = {}

# --- Helper: Setup the Code Review Graph ---
def create_code_review_graph():
    engine = WorkflowEngine()
    
    # 1. Add Nodes
    engine.add_node("extract", tool_registry["extract_functions"])
    engine.add_node("complexity", tool_registry["check_complexity"])
    engine.add_node("detect", tool_registry["detect_issues"])
    engine.add_node("evaluate", tool_registry["evaluate_quality"])
    engine.add_node("improve", tool_registry["suggest_improvements"])
    
    # 2. Add Edges (Flow)
    engine.set_entry_point("extract")
    engine.add_edge("extract", "complexity")
    engine.add_edge("complexity", "detect")
    engine.add_edge("detect", "evaluate")
    
    # 3. Add Loop / Condition
    engine.add_conditional_edge(
        from_node="evaluate", 
        condition_key="status", 
        routing_map={
            "failed": "improve", # Loop back if failed
            "passed": None       # End if passed
        }
    )
    engine.add_edge("improve", "detect") # Re-check after improving
    
    return engine

# ==========================================
# CHANGE STARTS HERE
# ==========================================

# Initialize graph on startup
code_review_engine = create_code_review_graph()
graphs_db["code-review-v1"] = code_review_engine

# VISUALIZE HERE: This prints the graph when the server starts
print("\n--- SERVER STARTUP: VISUALIZING GRAPH ARCHITECTURE ---")
code_review_engine.visualize()
print("------------------------------------------------------\n")

# ==========================================
# CHANGE ENDS HERE
# ==========================================

@app.get("/")
def home():
    return {"message": "Agent Workflow Engine is Running"}

@app.post("/graph/run/{graph_id}")
async def run_graph(graph_id: str, payload: Dict[str, Any]):
    if graph_id not in graphs_db:
        raise HTTPException(status_code=404, detail="Graph not found")
    
    # Handle inputs whether they come as direct dict or wrapped in "initial_state"
    initial_state = payload.get("initial_state", payload)

    engine = graphs_db[graph_id]
    result = await engine.run(initial_state)
    
    run_id = str(uuid.uuid4())
    runs_db[run_id] = result
    
    return {
        "run_id": run_id,
        "status": "completed",
        "final_state": result["state"],
        "logs": result["logs"]
    }

@app.get("/graph/state/{run_id}")
async def get_state(run_id: str):
    if run_id not in runs_db:
        raise HTTPException(status_code=404, detail="Run ID not found")
    return runs_db[run_id]