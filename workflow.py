workflow_engine = '''from typing import Dict, Any, Callable, List, Optional, Union
from dataclasses import dataclass, field
import uuid
import copy
from datetime import datetime


@dataclass
class State:
    """Shared state that flows through workflow nodes"""
    data: Dict[str, Any] = field(default_factory=dict)
    
    def get(self, key: str, default=None):
        return self.data.get(key, default)
    
    def set(self, key: str, value: Any):
        self.data[key] = value
        return self
    
    def update(self, updates: Dict[str, Any]):
        self.data.update(updates)
        return self
    
    def copy(self):
        return State(data=copy.deepcopy(self.data))


@dataclass
class ExecutionLog:
    """Log entry for each node execution"""
    node_name: str
    input_state: Dict[str, Any]
    output_state: Dict[str, Any]
    timestamp: str
    success: bool
    error: Optional[str] = None


class WorkflowGraph:
    """Core workflow graph engine"""
    
    def __init__(self, graph_id: Optional[str] = None):
        self.graph_id = graph_id or str(uuid.uuid4())
        self.nodes: Dict[str, Callable] = {}
        self.edges: Dict[str, Union[str, Callable]] = {}
        self.entry_node: Optional[str] = None
        self.tools: Dict[str, Callable] = {}
        
    def add_node(self, name: str, function: Callable):
        """Register a node (Python function)"""
        self.nodes[name] = function
        if self.entry_node is None:
            self.entry_node = name
            
    def add_edge(self, from_node: str, to_node: Union[str, Callable]):
        """Define edge between nodes"""
        self.edges[from_node] = to_node
        
    def add_conditional_edge(self, from_node: str, condition_func: Callable):
        """Add conditional branching"""
        self.edges[from_node] = condition_func
        
    def register_tool(self, name: str, function: Callable):
        """Register a tool that nodes can use"""
        self.tools[name] = function
        
    def execute(self, initial_state: State, max_iterations: int = 100):
        """Execute the workflow"""
        current_state = initial_state.copy()
        execution_log = []
        current_node = self.entry_node
        iterations = 0
        
        while current_node and iterations < max_iterations:
            if current_node not in self.nodes:
                break
                
            iterations += 1
            
            try:
                input_snapshot = copy.deepcopy(current_state.data)
                node_func = self.nodes[current_node]
                
                # Pass tools if node accepts them
                import inspect
                sig = inspect.signature(node_func)
                if 'tools' in sig.parameters:
                    current_state = node_func(current_state, tools=self.tools)
                else:
                    current_state = node_func(current_state)
                
                output_snapshot = copy.deepcopy(current_state.data)
                
                execution_log.append(ExecutionLog(
                    node_name=current_node,
                    input_state=input_snapshot,
                    output_state=output_snapshot,
                    timestamp=datetime.now().isoformat(),
                    success=True
                ))
                
            except Exception as e:
                execution_log.append(ExecutionLog(
                    node_name=current_node,
                    input_state=copy.deepcopy(current_state.data),
                    output_state=copy.deepcopy(current_state.data),
                    timestamp=datetime.now().isoformat(),
                    success=False,
                    error=str(e)
                ))
                break
            
            # Determine next node
            if current_node in self.edges:
                next_node = self.edges[current_node]
                
                if callable(next_node):
                    current_node = next_node(current_state)
                else:
                    current_node = next_node
            else:
                current_node = None
                
        return current_state, execution_log
'''

print(workflow_engine)