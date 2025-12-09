from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class EdgeDefinition(BaseModel):
    from_node: str
    to_node: str
    condition: Optional[str] = None 

class GraphCreateRequest(BaseModel):
    name: str
    nodes: List[str]
    edges: List[EdgeDefinition]
    start_node: str

class ExecutionResponse(BaseModel):
    run_id: str
    status: str
    final_state: Optional[Dict[str, Any]] = None
    logs: List[str]