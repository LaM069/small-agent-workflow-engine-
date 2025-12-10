main_code = '''from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

from workflow_engine import WorkflowGraph, State

app = FastAPI(title="Minimal Workflow Engine", version="1.0.0")

# In-memory storage
graphs: Dict[str, WorkflowGraph] = {}
runs: Dict[str, Dict[str, Any]] = {}

# ==================== Pydantic Models ====================

class NodeDefinition(BaseModel):
    name: str
    function_code: Optional[str] = None

class EdgeDefinition(BaseModel):
    from_node: str
    to_node: str
    condition: Optional[str] = None

class GraphCreateRequest(BaseModel):
    nodes: List[NodeDefinition]
    edges: List[EdgeDefinition]
    tools: Optional[Dict[str, str]] = None

class GraphRunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]
    max_iterations: Optional[int] = 100

# ==================== API Endpoints ====================

@app.get("/")
async def root():
    return {
        "message": "Workflow Engine API",
        "version": "1.0.0",
        "endpoints": {
            "POST /graph/create": "Create a new workflow",
            "POST /graph/run": "Execute a workflow",
            "GET /graph/state/{run_id}": "Get run results",
            "GET /graphs": "List all graphs"
        }
    }

@app.post("/graph/create")
async def create_graph(request: GraphCreateRequest):
    """Create a new workflow graph"""
    try:
        graph = WorkflowGraph()
        
        # Register tools
        if request.tools:
            for tool_name, tool_code in request.tools.items():
                tool_func = compile_function(tool_code, tool_name)
                graph.register_tool(tool_name, tool_func)
        
        # Add nodes
        for node in request.nodes:
            if node.function_code:
                node_func = compile_function(node.function_code, node.name)
                graph.add_node(node.name, node_func)
        
        # Add edges
        for edge in request.edges:
            if edge.condition:
                condition_func = compile_function(edge.condition, f"{edge.from_node}_condition")
                graph.add_conditional_edge(edge.from_node, condition_func)
            else:
                graph.add_edge(edge.from_node, edge.to_node)
        
        graphs[graph.graph_id] = graph
        
        return {
            "graph_id": graph.graph_id,
            "message": "Graph created successfully",
            "nodes_count": len(graph.nodes),
            "edges_count": len(graph.edges)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/graph/run")
async def run_graph(request: GraphRunRequest):
    """Execute a workflow graph"""
    if request.graph_id not in graphs:
        raise HTTPException(status_code=404, detail="Graph not found")
    
    try:
        graph = graphs[request.graph_id]
        initial_state = State(data=request.initial_state)
        
        final_state, execution_log = graph.execute(
            initial_state, 
            max_iterations=request.max_iterations
        )
        
        run_id = str(uuid.uuid4())
        runs[run_id] = {
            "run_id": run_id,
            "graph_id": request.graph_id,
            "final_state": final_state.data,
            "execution_log": [
                {
                    "node_name": log.node_name,
                    "input_state": log.input_state,
                    "output_state": log.output_state,
                    "timestamp": log.timestamp,
                    "success": log.success,
                    "error": log.error
                }
                for log in execution_log
            ],
            "completed_at": datetime.now().isoformat()
        }
        
        return runs[run_id]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/graph/state/{run_id}")
async def get_run_state(run_id: str):
    """Get the state of a workflow run"""
    if run_id not in runs:
        raise HTTPException(status_code=404, detail="Run not found")
    return runs[run_id]

@app.get("/graphs")
async def list_graphs():
    """List all created graphs"""
    return {
        "graphs": [
            {
                "graph_id": gid,
                "nodes": list(graph.nodes.keys()),
                "edges": len(graph.edges)
            }
            for gid, graph in graphs.items()
        ]
    }
def compile_function(code: str, func_name: str) -> callable:
    """Compile Python code string into callable"""
    namespace = {}
    exec(code, namespace)
    for name, obj in namespace.items():
        if callable(obj) and not name.startswith('__'):
            return obj
    raise ValueError(f"No callable function found for {func_name}")
'''