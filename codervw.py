example_code = '''"""
Example: Code Review Mini-Agent Workflow
Demonstrates all core features: nodes, edges, branching, looping, tools
"""

from workflow_engine import WorkflowGraph, State
from typing import Dict, List

def create_code_review_workflow():
    """Create the Code Review workflow"""
    
    graph = WorkflowGraph()
    
    # ========== Register Tools ==========
    
    def calculate_complexity(code: str) -> int:
        """Calculate cyclomatic complexity"""
        complexity = 0
        complexity += code.count('if ')
        complexity += code.count('for ')
        complexity += code.count('while ')
        complexity += code.count('def ')
        return max(1, complexity)
    
    def detect_smells(code: str) -> List[str]:
        """Detect basic code smells"""
        issues = []
        if len(code) > 500:
            issues.append("Function too long")
        if code.count('\\n\\n\\n') > 0:
            issues.append("Excessive blank lines")
        if 'TODO' in code or 'FIXME' in code:
            issues.append("Contains TODO/FIXME comments")
        if code.count('global ') > 0:
            issues.append("Uses global variables")
        return issues
    
    graph.register_tool('calculate_complexity', calculate_complexity)
    graph.register_tool('detect_smells', detect_smells)
    
    # ========== Define Nodes ==========
    
    def extract_functions(state: State) -> State:
        """Node 1: Extract function names from code"""
        code = state.get('code', '')
        functions = []
        for line in code.split('\\n'):
            if line.strip().startswith('def '):
                func_name = line.split('def ')[1].split('(')[0]
                functions.append(func_name)
        state.set('functions', functions)
        state.set('function_count', len(functions))
        return state
    
    def check_complexity(state: State, tools: Dict) -> State:
        """Node 2: Calculate complexity using tools"""
        code = state.get('code', '')
        complexity = tools['calculate_complexity'](code)
        state.set('complexity', complexity)
        return state
    
    def detect_issues(state: State, tools: Dict) -> State:
        """Node 3: Detect code smells using tools"""
        code = state.get('code', '')
        issues = tools['detect_smells'](code)
        state.set('issues', issues)
        state.set('issue_count', len(issues))
        return state
    
    def suggest_improvements(state: State) -> State:
        """Node 4: Generate improvement suggestions"""
        suggestions = []
        complexity = state.get('complexity', 0)
        issues = state.get('issues', [])
        
        if complexity > 10:
            suggestions.append("Refactor to reduce cyclomatic complexity")
        if 'Function too long' in issues:
            suggestions.append("Break down into smaller functions")
        if 'Uses global variables' in issues:
            suggestions.append("Avoid global variables, use parameters")
        
        state.set('suggestions', suggestions)
        
        # Calculate quality score
        quality_score = 100 - (complexity * 2) - (len(issues) * 10)
        quality_score = max(0, min(100, quality_score))
        state.set('quality_score', quality_score)
        
        return state
    
    def complete(state: State) -> State:
        """Final node: Mark as complete"""
        state.set('status', 'completed')
        return state
    
    # ========== Conditional Routing (Looping) ==========
    
    def quality_check_routing(state: State) -> str:
        """Decide whether to loop or complete based on quality score"""
        quality_score = state.get('quality_score', 0)
        threshold = state.get('quality_threshold', 70)
        iterations = state.get('iterations', 0)
        
        state.set('iterations', iterations + 1)
        
        # Loop until quality is good OR max iterations reached
        if quality_score >= threshold or iterations >= 3:
            return 'complete'
        else:
            return 'suggest_improvements'  # Loop back
    
    # ========== Build Graph ==========
    
    graph.add_node('extract_functions', extract_functions)
    graph.add_node('check_complexity', check_complexity)
    graph.add_node('detect_issues', detect_issues)
    graph.add_node('suggest_improvements', suggest_improvements)
    graph.add_node('complete', complete)
    
    # Define edges (workflow flow)
    graph.add_edge('extract_functions', 'check_complexity')
    graph.add_edge('check_complexity', 'detect_issues')
    graph.add_edge('detect_issues', 'suggest_improvements')
    graph.add_conditional_edge('suggest_improvements', quality_check_routing)
    
    return graph


# ========== Test the Workflow ==========

if __name__ == "__main__":
    # Create workflow
    workflow = create_code_review_workflow()
    
    # Sample code to review
    test_code = """
def calculate_total(items):
    total = 0
    for item in items:
        if item > 0:
            total += item
    return total

def process_data(data):
    # TODO: Optimize this
    result = []
    for i in range(len(data)):
        if data[i] > 10:
            result.append(data[i] * 2)
    return result
"""
    
    # Execute workflow
    initial_state = State(data={
        'code': test_code,
        'quality_threshold': 70,
        'iterations': 0
    })
    
    final_state, logs = workflow.execute(initial_state)
    
    # Print results
    print("=" * 60)
    print("CODE REVIEW RESULTS")
    print("=" * 60)
    print(f"Functions found: {final_state.get('functions')}")
    print(f"Complexity score: {final_state.get('complexity')}")
    print(f"Issues detected: {final_state.get('issues')}")
    print(f"Suggestions: {final_state.get('suggestions')}")
    print(f"Quality score: {final_state.get('quality_score')}/100")
    print(f"Total iterations: {final_state.get('iterations')}")
    print(f"Status: {final_state.get('status')}")
    print("=" * 60)
    
    # Print execution log
    print("\\nEXECUTION LOG:")
    for i, log in enumerate(logs, 1):
        print(f"{i}. {log.node_name} - {'✓' if log.success else '✗'}")
'''

print(example_code)