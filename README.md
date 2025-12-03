# NeuroFlow 🧠✨

[![PyPI version](https://badge.fury.io/py/neuroflow-viz.svg)](https://badge.fury.io/py/neuroflow-viz)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://img.shields.io/badge/tests-27%20passed-brightgreen)](https://github.com/Luc0-0/NeuroFlow)

A lightweight dataflow tracer for Python functions. NeuroFlow automatically captures arithmetic operations and builds visual computational graphs, making it easy to understand, debug, and explain how your code works.

```bash
pip install neuroflow-viz
```

## Quick Start

```python
from neuroflow import trace

@trace
def compound_interest(principal, rate, years):
    return principal * (1 + rate)**years

result, graph = compound_interest(1000, 0.08, 3)
print(f"Result: ${result:.2f}")  # $1259.71
graph.save_dot("interest.dot")  # Visualize at https://dreampuf.github.io/GraphvizOnline/
```

## Features

- **🎯 One-line integration** - Just add `@trace` decorator
- **📊 Visual dataflow graphs** - See exactly how values flow through calculations
- **🎨 Human-friendly output** - Emojis, colors, and clear step-by-step visualization
- **🔧 Multiple export formats** - DOT files for Graphviz rendering
- **⚡ Lightweight** - No heavy dependencies, pure Python
- **🔒 Production ready** - Thread-safe, type-safe, comprehensive test suite
- **📚 Educational** - Perfect for teaching algorithms and debugging math
- **🧮 Comprehensive** - Supports arithmetic, comparisons, and nested data structures

## What It Does

NeuroFlow traces arithmetic operations in your Python functions and creates visual graphs showing:

- **Data flow** - How values move through calculations
- **Operation sequence** - Step-by-step computation order
- **Intermediate results** - Values at each calculation step
- **Function structure** - Visual representation of mathematical logic

**Before NeuroFlow:** Your function is a black box 📦  
**After NeuroFlow:** Every step is crystal clear! 🔍

## Visualizations

NeuroFlow generates clean, readable computational graphs:

### 💰 **Compound Interest** - Watch Your Money Grow!
![Compound Interest Graph](https://raw.githubusercontent.com/Luc0-0/NeuroFlow/main/images/compound.png)
*Every step from $1000 → $1259.71 visualized with emojis and colors*

### 📐 **Distance Formula** - Geometry Made Visual
![Distance Formula Graph](https://raw.githubusercontent.com/Luc0-0/NeuroFlow/main/images/distance.png)
*See Pythagorean theorem in action: 3² + 4² = 5²*

### 🔢 **Quadratic Formula** - Algebra Comes Alive
![Quadratic Formula Graph](https://raw.githubusercontent.com/Luc0-0/NeuroFlow/main/images/quadratic.png)
*Watch the discriminant calculation unfold step-by-step*

### 🧠 **Neural Network** - AI Demystified
![Neural Activation Graph](https://raw.githubusercontent.com/Luc0-0/NeuroFlow/main/images/Nueral.png)
*See how artificial neurons actually "think"*

## Real-World Examples

### 1. Physics Simulation - Projectile Motion
```python
@trace
def projectile_range(velocity, angle, gravity=9.81):
    """Calculate projectile range with air resistance ignored"""
    import math
    angle_rad = math.radians(angle)
    return (velocity**2 * math.sin(2 * angle_rad)) / gravity

range_m, graph = projectile_range(50, 45)  # 50 m/s at 45°
# Visualize physics calculations step-by-step
```

### 2. Financial Modeling - Loan Amortization
```python
@trace
def monthly_payment(principal, annual_rate, years):
    """Calculate monthly loan payment"""
    monthly_rate = annual_rate / 12
    num_payments = years * 12
    factor = (1 + monthly_rate)**num_payments
    return principal * (monthly_rate * factor) / (factor - 1)

payment, graph = monthly_payment(200000, 0.045, 30)
# Perfect for explaining loan calculations to clients
```

### 3. Machine Learning - Neural Network Forward Pass
```python
@trace
def neural_forward(inputs, weights, bias):
    """Simple neural network layer"""
    weighted_sum = sum(i * w for i, w in zip(inputs, weights))
    activated = weighted_sum + bias
    return 1 / (1 + (-activated)**2)  # Simplified sigmoid

output, graph = neural_forward([0.5, 0.3, 0.8], [0.4, 0.7, 0.2], -0.1)
# Visualize how neural networks process information
```

### 4. Algorithm Analysis - Sorting Metrics
```python
@trace
def bubble_sort_metrics(arr):
    """Count comparisons and swaps in bubble sort"""
    comparisons = 0
    swaps = 0
    n = len(arr)
    
    for i in range(n):
        for j in range(0, n - i - 1):
            comparisons = comparisons + 1
            if arr[j] > arr[j + 1]:
                swaps = swaps + 1
    
    return comparisons + swaps  # Total operations

ops, graph = bubble_sort_metrics([64, 34, 25, 12, 22, 11, 90])
# Analyze algorithm complexity visually
```

### 5. Game Development - Collision Detection
```python
@trace
def circle_collision(x1, y1, r1, x2, y2, r2):
    """Check if two circles collide"""
    dx = x2 - x1
    dy = y2 - y1
    distance = (dx**2 + dy**2)**0.5
    min_distance = r1 + r2
    return distance - min_distance  # Negative = collision

collision_depth, graph = circle_collision(10, 10, 5, 15, 15, 8)
# Debug game physics calculations
```

## Interactive Demo

Run the included examples:

```bash
git clone https://github.com/Luc0-0/NeuroFlow.git
cd NeuroFlow
python demo.py  # Generates 4 example visualizations
```

## Visualization Options

### Online (Recommended)
1. Copy your `.dot` file content
2. Paste at [GraphvizOnline](https://dreampuf.github.io/GraphvizOnline/)
3. View instantly in your browser

### Local Rendering
```bash
# Install Graphviz
sudo apt-get install graphviz  # Ubuntu/Debian
brew install graphviz          # macOS
# Windows: Download from graphviz.org

# Generate images
dot -Tpng graph.dot -o graph.png
dot -Tsvg graph.dot -o graph.svg
```

## API Reference

### Core Decorator
```python
@trace
def your_function(args):
    return result

result, graph = your_function(inputs)
```

### Graph Methods
```python
# Text summary of operations
print(graph.summary())

# Export to DOT format
graph.save_dot("output.dot")
dot_string = graph.to_dot()

# Access nodes and edges
print(f"Nodes: {len(graph.nodes)}")
print(f"Edges: {len(graph.edges)}")
```

### Utility Functions
```python
from neuroflow import visualize_graph

# Generate and optionally save DOT file
dot_string = visualize_graph(graph, "output.dot")
```

## Supported Operations

### ✅ Fully Supported
- **Arithmetic**: `+`, `-`, `*`, `/`, `//`, `%`, `**`
- **Unary**: `-x`, `abs(x)`
- **Comparisons**: `==`, `<`, `<=`, `>`, `>=` (return regular bools)
- **Data types**: `int`, `float`, `complex`, `bool`
- **Containers**: `list`, `tuple`, `dict` (recursive tracing)

### ⚠️ Limitations
- **Control flow**: `if`, `for`, `while` statements are not traced
- **Function calls**: Only arithmetic within the decorated function is captured
- **Object methods**: Method calls on custom objects are not traced
- **Built-in functions**: `len()`, `max()`, `min()` etc. are not traced
- **String operations**: String manipulation is not supported

### 🔄 Coming Soon
- Control flow visualization
- Function call tracing
- Custom object support
- Interactive web viewer

## Error Handling

NeuroFlow preserves original function behavior and error messages:

```python
@trace
def risky_calculation(x):
    return x / 0

try:
    result, graph = risky_calculation(10)
except ZeroDivisionError as e:
    print(f"Error caught: {e}")  # Original error preserved
    # Graph still contains operations up to the error
```

## Technical Details

- **Thread-safe**: Each graph maintains its own node counter
- **Type hints**: Full typing support for better IDE integration
- **Performance**: Minimal overhead - only traces arithmetic operations
- **Testing**: 27 comprehensive tests covering all functionality
- **Python versions**: 3.8+ supported

## Use Cases

- **Education**: Teaching algorithms and mathematical concepts
- **Debugging**: Understanding complex calculations step-by-step
- **Documentation**: Visual documentation of computational logic
- **Research**: Analyzing and explaining mathematical models
- **Presentations**: Making code behavior clear to non-programmers
- **Code review**: Understanding unfamiliar mathematical code

## Contributing

We welcome contributions! Here's how you can help:

### 🐛 Bug Reports
- Open an issue with a minimal reproduction case
- Include Python version and NeuroFlow version
- Describe expected vs actual behavior

### 💡 Feature Requests
- Check existing issues first
- Describe the use case and expected behavior
- Consider contributing a PR!

### 🔧 Development
```bash
git clone https://github.com/Luc0-0/NeuroFlow.git
cd NeuroFlow
pip install -e .[dev]  # Install in development mode
python -m pytest       # Run tests
```

### 📋 Roadmap
- [ ] Control flow visualization (if/for/while)
- [ ] Function call tracing
- [ ] Interactive web viewer
- [ ] Custom object support
- [ ] Performance optimizations
- [ ] More export formats (JSON, XML)

### 🤝 Community
- ⭐ Star the repo if you find it useful
- 🐦 Share on social media
- 📝 Write blog posts or tutorials
- 🗣️ Present at meetups or conferences

## Installation & Documentation

```bash
pip install neuroflow-viz
```

- **PyPI**: https://pypi.org/project/neuroflow-viz/
- **GitHub**: https://github.com/Luc0-0/NeuroFlow
- **Issues**: https://github.com/Luc0-0/NeuroFlow/issues
- **Discussions**: https://github.com/Luc0-0/NeuroFlow/discussions

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Citation

If you use NeuroFlow in academic work, please cite:

```bibtex
@software{neuroflow2024,
  title={NeuroFlow: Dataflow Visualization for Python Functions},
  author={Nipun Sujesh},
  year={2024},
  url={https://github.com/Luc0-0/NeuroFlow}
}
```

---

**Made with ❤️ by [Nipun Sujesh](https://github.com/Luc0-0)**
