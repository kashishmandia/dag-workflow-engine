import asyncio
from typing import Callable, Dict, Any, List, Optional

class WorkflowEngine:
    def __init__(self):
        self.nodes: Dict[str, Callable] = {}
        self.edges: Dict[str, Any] = {} 
        self.entry_point: str = None

    def add_node(self, name: str, func: Callable):
        self.nodes[name] = func

    def set_entry_point(self, name: str):
        self.entry_point = name

    def add_edge(self, from_node: str, to_node: str):
        self.edges[from_node] = to_node

    def add_conditional_edge(self, from_node: str, condition_key: str, routing_map: Dict[Any, str]):
        self.edges[from_node] = {
            "type": "conditional",
            "key": condition_key,
            "map": routing_map
        }

    def visualize(self):
        """Prints a visual map of the workflow structure."""
        print("\n╔════ WORKFLOW GRAPH ARCHITECTURE ════╗")
        print(f"║ Entry Point: [{self.entry_point}]") 
        print("╟─────────────────────────────────────╢")
        
        for start, target in self.edges.items():
            # Check if the target is a dictionary (indicating a conditional edge)
            if isinstance(target, dict) and target.get("type") == "conditional":
                condition_key = target.get("key", "condition")
                mapping = target.get("map", {})
                
                # Format paths (e.g., "failed -> improve | passed -> End")
                paths = []
                for val, next_node in mapping.items():
                    node_name = next_node if next_node else "END"
                    paths.append(f"'{val}' → [{node_name}]")
                
                paths_str = " | ".join(paths)
                print(f"║  [{start}] ──< ?{condition_key} >──> ({paths_str})")
            
            else:
                # It is a standard direct edge
                print(f"║  [{start}] ──> [{target}]")
            
        print("╚═════════════════════════════════════╝\n")

    async def run(self, initial_state: Dict[str, Any]) -> Dict[str, Any]:
        state = initial_state.copy()
        current_node = self.entry_point
        logs = []
        steps = 0
        max_steps = 20 # Prevent infinite loops

        while current_node is not None and steps < max_steps:
            steps += 1
            logs.append(f"Executing node: {current_node}")
            
            func = self.nodes.get(current_node)
            if not func:
                logs.append(f"Error: Node {current_node} not found.")
                break

            # Support both Async and Sync functions
            if asyncio.iscoroutinefunction(func):
                result_update = await func(state)
            else:
                result_update = func(state)
            
            if result_update:
                state.update(result_update)

            # Determine next node
            next_rule = self.edges.get(current_node)
            
            if next_rule is None:
                logs.append("End of graph reached.")
                current_node = None
                
            elif isinstance(next_rule, str):
                current_node = next_rule
                
            elif isinstance(next_rule, dict) and next_rule.get("type") == "conditional":
                key = next_rule["key"]
                val = state.get(key)
                routing_map = next_rule["map"]
                
                if val in routing_map:
                    current_node = routing_map[val]
                else:
                    logs.append(f"Condition not met for key {key}={val}. Stopping.")
                    current_node = None
            
        return {"state": state, "logs": logs}