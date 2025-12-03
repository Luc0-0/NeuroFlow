#!/usr/bin/env python3
"""
NeuroFlow Demo - Perfect examples showcasing dataflow visualization.
"""

from neuroflow import trace


@trace
def quadratic_formula(a, b, c):
    """Solve quadratic equation: ax² + bx + c = 0"""
    discriminant = b**2 - 4*a*c
    sqrt_discriminant = discriminant**0.5
    return (-b + sqrt_discriminant) / (2*a)


@trace
def compound_interest(principal, rate, years):
    """Calculate compound interest: A = P(1 + r)^t"""
    return principal * (1 + rate)**years


@trace
def distance_formula(x1, y1, x2, y2):
    """Calculate distance between two points"""
    dx = x2 - x1
    dy = y2 - y1
    return (dx**2 + dy**2)**0.5


@trace
def neural_activation(x, weight, bias):
    """Simple neural network activation: sigmoid(wx + b)"""
    linear = weight * x + bias
    # Simplified sigmoid approximation for demo
    return 1 / (1 + (-linear)**2)


def main():
    """Generate perfect demo visualizations."""
    print("NeuroFlow Demo - Advanced Dataflow Visualization")
    print("=" * 55)
    
    demos = [
        {
            'name': 'Quadratic Formula',
            'func': quadratic_formula,
            'args': (1, -5, 6),
            'desc': 'Solve x^2 - 5x + 6 = 0',
            'file': 'quadratic_demo'
        },
        {
            'name': 'Compound Interest',
            'func': compound_interest,
            'args': (1000, 0.08, 3),
            'desc': '$1000 at 8% for 3 years',
            'file': 'compound_demo'
        },
        {
            'name': 'Distance Formula',
            'func': distance_formula,
            'args': (0, 0, 3, 4),
            'desc': 'Distance from (0,0) to (3,4)',
            'file': 'distance_demo'
        },
        {
            'name': 'Neural Activation',
            'func': neural_activation,
            'args': (2.5, 0.7, -1.2),
            'desc': 'Neural network activation',
            'file': 'neural_demo'
        }
    ]
    
    for i, demo in enumerate(demos, 1):
        print(f"\n[{i}] {demo['name']}")
        print(f"    Formula: {demo['desc']}")
        
        # Run the traced function
        result, graph = demo['func'](*demo['args'])
        
        print(f"    Result: {result:.4f}")
        print(f"    Nodes: {len(graph.nodes)} | Edges: {len(graph.edges)}")
        
        # Save enhanced DOT file
        filename = f"{demo['file']}.dot"
        graph.save_dot(filename, detailed=True)
        print(f"    Saved: {filename}")
    
    print("\n" + "=" * 55)
    print("VISUALIZATION COMPLETE!")
    print("=" * 55)
    print("\nView graphs online:")
    print("  1. Go to: https://dreampuf.github.io/GraphvizOnline/")
    print("  2. Copy content from any .dot file")
    print("  3. Paste and see beautiful visualization!")
    
    print("\nOr install Graphviz locally:")
    print("  dot -Tpng filename.dot -o filename.png")
    
    print(f"\nGenerated files:")
    import os
    for file in sorted(os.listdir(".")):
        if file.endswith(".dot"):
            print(f"  - {file}")


if __name__ == "__main__":
    main()