# neuroflow.py
#
#    _   _                      _____ _
#   | \ | | ___ _   _ _ __ ___ |  ___| | _____      __
#   |  \| |/ _ \ | | | '__/ _ \| |_  | |/ _ \ \ /\ / /
#   | |\  |  __/ |_| | | | (_) |  _| | | (_) \ V  V /
#   |_| \_|\___|\__,_|_|  \___/|_|   |_|\___/ \_/\_/
#
#   v0.3 — because sometimes you want to know *how* you got that number
#
# A dataflow tracer for Python functions. Wrap your math in @trace,
# get a DAG of everything that happened. Great for debugging,
# terrible for pretending your code is simple.

from __future__ import annotations
import inspect
import os
from typing import Any, Dict, List, Tuple, Callable
from collections.abc import Mapping, Sequence


# ════════════════════════════════════════════════════════════════════════════
#  Core data structures
# ════════════════════════════════════════════════════════════════════════════

class Node:
    """
    A single node in the dataflow graph.
    
    Think of it as a snapshot: "here's an operation, here's what went in,
    here's what came out."
    """

    __slots__ = ('id', 'graph', 'op', 'parents', 'value', 'label', 'meta')

    def __init__(
        self,
        graph: "Graph",
        op: str,
        parents: List["Node"] | None,
        value: Any,
        label: str | None = None,
        meta: Dict[str, Any] | None = None,
    ):
        self.id = graph._mint_id()
        self.graph = graph
        self.op = op
        self.parents = parents or []
        self.value = value
        self.label = label or f"{op}_{self.id}"
        self.meta = meta or {}

        graph._adopt(self)

    def __repr__(self) -> str:
        return f"Node(#{self.id} {self.op}={self.value})"


class Graph:
    """
    A directed acyclic graph of how values were computed.
    
    Each node is an operation; edges point from inputs to outputs.
    """

    def __init__(self, name: str = "graph"):
        self.name = name
        self.nodes: List[Node] = []
        self.edges: List[Tuple[int, int]] = []
        self.outputs: List[Node] = []
        self._id_counter = 0

    def _mint_id(self) -> int:
        self._id_counter += 1
        return self._id_counter

    def _adopt(self, node: Node) -> None:
        self.nodes.append(node)
        for parent in node.parents:
            self.edges.append((parent.id, node.id))

    # ── Node factories ──────────────────────────────────────────────────────

    def input(self, name: str, value: Any) -> Node:
        return Node(self, "input", [], value, label=name, meta={"role": "input"})

    def const(self, value: Any) -> Node:
        return Node(self, "const", [], value, label=repr(value), meta={"role": "const"})

    def op(
        self,
        name: str,
        parents: List[Node],
        value: Any,
        label: str | None = None,
        meta: Dict[str, Any] | None = None,
    ) -> Node:
        return Node(self, name, parents, value, label=label, meta=meta or {})

    # ── Ancestry helpers ────────────────────────────────────────────────────

    def _ancestors(self, targets: List[Node], max_depth: int | None = None) -> set:
        """Walk backwards from targets, collecting all ancestor nodes."""
        visited = set()
        stack = [(n, 0) for n in targets]
        while stack:
            node, depth = stack.pop()
            if node.id in visited:
                continue
            if max_depth is not None and depth > max_depth:
                continue
            visited.add(node.id)
            for p in node.parents:
                stack.append((p, depth + 1))
        return visited

    def _topo_sort(self, node_ids: set) -> List[Node]:
        """Return nodes in topological order (inputs first, outputs last)."""
        id_to_node = {n.id: n for n in self.nodes if n.id in node_ids}
        in_degree = {nid: 0 for nid in node_ids}
        for n in id_to_node.values():
            for p in n.parents:
                if p.id in node_ids:
                    in_degree[n.id] += 1

        queue = [nid for nid, deg in in_degree.items() if deg == 0]
        result = []
        while queue:
            nid = queue.pop(0)
            result.append(id_to_node[nid])
            for n in id_to_node.values():
                if nid in [p.id for p in n.parents]:
                    in_degree[n.id] -= 1
                    if in_degree[n.id] == 0:
                        queue.append(n.id)
        return result

    # ── Export ──────────────────────────────────────────────────────────────

    def to_dot(self, show_values: bool = True, compact: bool = False) -> str:
        """
        Export to Graphviz DOT format.
        
        show_values: include computed values in labels
        compact: minimal labels for dense graphs
        """
        lines = [
            f'digraph "{self.name}" {{',
            '  rankdir=TB;',
            '  node [fontname="Helvetica", fontsize=11];',
            '  edge [fontname="Helvetica", fontsize=9];',
            f'  label="{self.name}";',
            '  labelloc="t";',
            '  splines=ortho;',
        ]

        # human-friendly operation names
        op_names = {
            'add': 'add', 'sub': 'subtract', 'mul': 'multiply', 'div': 'divide',
            'pow': 'power', 'neg': 'negate', 'abs': 'absolute',
            'floordiv': 'floor div', 'mod': 'modulo',
        }
        op_symbols = {
            'add': '+', 'sub': '−', 'mul': '×', 'div': '÷',
            'pow': '^', 'neg': '−', 'abs': '|x|',
            'floordiv': '//', 'mod': '%',
        }

        def pretty(val):
            if isinstance(val, float):
                return f"{val:.4g}" if not val.is_integer() else str(int(val))
            return str(val)

        def escape(s):
            return str(s).replace('"', '\\"').replace('\n', '\\n')

        output_ids = {n.id for n in self.outputs}

        for n in self.nodes:
            val = pretty(n.value) if show_values else ""
            is_output = n.id in output_ids

            if n.op == 'input':
                if compact:
                    lbl = n.label
                else:
                    lbl = f"{n.label}\\n= {val}" if show_values else n.label
                style = 'fillcolor="#b3d9ff", shape=ellipse, style="filled,bold"'
            elif n.op == 'const':
                lbl = val if show_values else "const"
                style = 'fillcolor="#e0e0e0", shape=box, style=filled'
            else:
                sym = op_symbols.get(n.op, n.op)
                name = op_names.get(n.op, n.op)
                if compact:
                    lbl = sym
                else:
                    lbl = f"{name}\\n{sym} = {val}" if show_values else f"{name}\\n{sym}"
                style = 'fillcolor="#fff9e6", shape=box, style=filled'

            if is_output:
                style = 'fillcolor="#c8e6c9", shape=box, style="filled,bold", penwidth=2'
                if not compact:
                    lbl = f"[OUT] {lbl}"

            lines.append(f'  {n.id} [label="{escape(lbl)}", {style}];')

        # rank inputs at top, outputs at bottom
        input_ids = [n.id for n in self.nodes if n.op == "input"]
        if input_ids:
            lines.append("  { rank=source; " + "; ".join(map(str, input_ids)) + "; }")
        if output_ids:
            lines.append("  { rank=sink; " + "; ".join(map(str, output_ids)) + "; }")

        # edges with role labels
        for n in self.nodes:
            roles = n.meta.get("roles", {})
            for idx, parent in enumerate(n.parents):
                role = roles.get(parent.id, "")
                if role and not compact:
                    lines.append(f'  {parent.id} -> {n.id} [label="{role}", fontsize=9, color="#666666"];')
                else:
                    lines.append(f'  {parent.id} -> {n.id} [color="#666666"];')

        if os.getenv("NEUROFLOW_NERD"):
            lines.append('  // You found the secret. Here, have a cookie: 🍪')

        lines.append("}")
        return "\n".join(lines)

    def save_dot(self, path: str, **kwargs) -> None:
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.to_dot(**kwargs))

    def summary(self, target: Node | None = None, depth: int | None = None) -> str:
        """
        Text dump of the graph (or subgraph leading to target).
        """
        if target is not None:
            relevant = self._ancestors([target], depth)
            nodes = self._topo_sort(relevant)
        elif self.outputs:
            relevant = self._ancestors(self.outputs, depth)
            nodes = self._topo_sort(relevant)
        else:
            nodes = self.nodes

        output_ids = {n.id for n in self.outputs}
        header = f"Graph '{self.name}': {len(nodes)} nodes, {len(self.edges)} edges"
        rows = []
        for n in nodes:
            parents = ", ".join(f"#{p.id}" for p in n.parents) or "-"
            marker = " <- OUTPUT" if n.id in output_ids else ""
            rows.append(f"  #{n.id:2} [{n.op:8}] {n.label:12} = {n.value}{marker}")
        return "\n".join([header] + rows)

    def explain(self, target: Node | None = None) -> str:
        """
        Human-readable narrative of how the result was computed.
        
        This is the "story mode" — great for understanding what happened.
        """
        if target is not None:
            targets = [target]
        elif self.outputs:
            targets = self.outputs
        elif self.nodes:
            targets = [self.nodes[-1]]
        else:
            return "Empty graph — nothing to explain."

        relevant = self._ancestors(targets)
        nodes = self._topo_sort(relevant)
        output_ids = {n.id for n in targets}

        op_verbs = {
            'add': 'Add', 'sub': 'Subtract', 'mul': 'Multiply', 'div': 'Divide',
            'pow': 'Raise', 'neg': 'Negate', 'abs': 'Take absolute value of',
            'floordiv': 'Floor-divide', 'mod': 'Take remainder of',
        }

        lines = [f"How we computed '{self.name}':\n"]
        step = 1

        for n in nodes:
            if n.op == "input":
                lines.append(f"  {step}. Start with {n.label} = {n.value}")
            elif n.op == "const":
                lines.append(f"  {step}. Use constant {n.value}")
            elif n.op == "len":
                lines.append(f"  {step}. Count length → {n.value}")
            elif n.op == "range":
                lines.append(f"  {step}. Generate range → {n.value}")
            else:
                verb = op_verbs.get(n.op, n.op.capitalize())
                if len(n.parents) == 2:
                    lhs, rhs = n.parents
                    roles = n.meta.get("roles", {})
                    lhs_role = roles.get(lhs.id, "left")
                    rhs_role = roles.get(rhs.id, "right")
                    lines.append(
                        f"  {step}. {verb} {lhs.value} ({lhs_role}) and {rhs.value} ({rhs_role}) -> {n.value}"
                    )
                elif len(n.parents) == 1:
                    p = n.parents[0]
                    lines.append(f"  {step}. {verb} {p.value} -> {n.value}")
                else:
                    lines.append(f"  {step}. {verb} -> {n.value}")
            step += 1

        lines.append("")
        for out in targets:
            lines.append(f"  => Result: {out.value}")

        return "\n".join(lines)


# ════════════════════════════════════════════════════════════════════════════
#  Traced values — where the operator overloading magic happens
# ════════════════════════════════════════════════════════════════════════════

class TracedValue:
    """
    A value that remembers where it came from.
    
    Do math with these, and every operation leaves a breadcrumb in the graph.
    """

    __slots__ = ('graph', 'node')

    def __init__(self, graph: Graph, node: Node):
        self.graph = graph
        self.node = node

    @property
    def value(self) -> Any:
        return self.node.value

    def __repr__(self) -> str:
        return f"Traced({self.value})"

    def _coerce(self, other: Any) -> "TracedValue":
        if isinstance(other, TracedValue):
            return other
        if isinstance(other, (int, float, complex)):
            return TracedValue(self.graph, self.graph.const(other))
        raise TypeError(f"Can't do math with {type(other).__name__}. Stick to numbers.")

    def _apply(self, other: Any, op: str, fn: Callable, lhs_role: str = "left", rhs_role: str = "right") -> "TracedValue":
        rhs = self._coerce(other)
        result = fn(self.value, rhs.value)
        meta = {"roles": {self.node.id: lhs_role, rhs.node.id: rhs_role}}
        node = self.graph.op(op, [self.node, rhs.node], result, meta=meta)
        return TracedValue(self.graph, node)

    def _rapply(self, other: Any, op: str, fn: Callable, lhs_role: str = "left", rhs_role: str = "right") -> "TracedValue":
        if isinstance(other, TracedValue):
            lhs = other
        elif isinstance(other, (int, float, complex)):
            lhs = TracedValue(self.graph, self.graph.const(other))
        else:
            raise TypeError(f"Can't do math with {type(other).__name__}.")

        result = fn(lhs.value, self.value)
        meta = {"roles": {lhs.node.id: lhs_role, self.node.id: rhs_role}}
        node = self.graph.op(op, [lhs.node, self.node], result, meta=meta)
        return TracedValue(self.graph, node)

    # ── Arithmetic ──────────────────────────────────────────────────────────

    def __add__(self, other):
        return self._apply(other, "add", lambda a, b: a + b)

    def __radd__(self, other):
        return self._rapply(other, "add", lambda a, b: a + b)

    def __sub__(self, other):
        return self._apply(other, "sub", lambda a, b: a - b)

    def __rsub__(self, other):
        return self._rapply(other, "sub", lambda a, b: a - b)

    def __mul__(self, other):
        return self._apply(other, "mul", lambda a, b: a * b)

    def __rmul__(self, other):
        return self._rapply(other, "mul", lambda a, b: a * b)

    def __truediv__(self, other):
        rhs = self._coerce(other)
        if rhs.value == 0:
            raise ZeroDivisionError("Nice try. Can't divide by zero.")
        return self._apply(other, "div", lambda a, b: a / b, "numerator", "denominator")

    def __rtruediv__(self, other):
        if self.value == 0:
            raise ZeroDivisionError("Nice try. Can't divide by zero.")
        return self._rapply(other, "div", lambda a, b: a / b, "numerator", "denominator")

    def __floordiv__(self, other):
        rhs = self._coerce(other)
        if rhs.value == 0:
            raise ZeroDivisionError("Floor division by zero? Bold move.")
        return self._apply(other, "floordiv", lambda a, b: a // b, "numerator", "denominator")

    def __mod__(self, other):
        rhs = self._coerce(other)
        if rhs.value == 0:
            raise ZeroDivisionError("Modulo by zero doesn't work either.")
        return self._apply(other, "mod", lambda a, b: a % b, "dividend", "divisor")

    def __pow__(self, other):
        return self._apply(other, "pow", lambda a, b: a ** b, "base", "exponent")

    def __neg__(self):
        result = -self.value
        node = self.graph.op("neg", [self.node], result, meta={"roles": {self.node.id: "value"}})
        return TracedValue(self.graph, node)

    def __abs__(self):
        result = abs(self.value)
        node = self.graph.op("abs", [self.node], result, meta={"roles": {self.node.id: "value"}})
        return TracedValue(self.graph, node)

    # ── Comparisons (plain bools) ───────────────────────────────────────────

    def __eq__(self, other):
        return self.value == (other.value if isinstance(other, TracedValue) else other)

    def __lt__(self, other):
        return self.value < (other.value if isinstance(other, TracedValue) else other)

    def __le__(self, other):
        return self.value <= (other.value if isinstance(other, TracedValue) else other)

    def __gt__(self, other):
        return self.value > (other.value if isinstance(other, TracedValue) else other)

    def __ge__(self, other):
        return self.value >= (other.value if isinstance(other, TracedValue) else other)


# ════════════════════════════════════════════════════════════════════════════
#  Wrapping / unwrapping
# ════════════════════════════════════════════════════════════════════════════

def _wrap(value: Any, name: str, graph: Graph) -> Any:
    if isinstance(value, (int, float, complex, bool)):
        return TracedValue(graph, graph.input(name, value))

    if isinstance(value, (list, tuple)):
        wrapped = [_wrap(v, f"{name}[{i}]", graph) for i, v in enumerate(value)]
        return type(value)(wrapped)

    if isinstance(value, dict):
        return {k: _wrap(v, f"{name}.{k}", graph) for k, v in value.items()}

    graph.input(name, f"<{type(value).__name__}>")
    return value


def _unwrap(value: Any) -> Any:
    if isinstance(value, TracedValue):
        return value.value
    if isinstance(value, Node):
        return value.value
    if isinstance(value, Mapping):
        return {k: _unwrap(v) for k, v in value.items()}
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        return type(value)(_unwrap(v) for v in value)
    return value


def _collect_output_nodes(value: Any) -> List[Node]:
    """Extract all nodes from a (possibly nested) return value."""
    if isinstance(value, TracedValue):
        return [value.node]
    if isinstance(value, Node):
        return [value]
    if isinstance(value, Mapping):
        nodes = []
        for v in value.values():
            nodes.extend(_collect_output_nodes(v))
        return nodes
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        nodes = []
        for v in value:
            nodes.extend(_collect_output_nodes(v))
        return nodes
    return []


# ════════════════════════════════════════════════════════════════════════════
#  The main event: @trace
# ════════════════════════════════════════════════════════════════════════════

def trace(fn: Callable) -> Callable:
    """
    Decorator that turns your function into a tiny dataflow lab.
    
    Usage:
        @trace
        def quadratic(a, b, c, x):
            return a*x**2 + b*x + c
    
        result, graph = quadratic(1, -3, 2, 5)
        print(graph.explain())  # human-readable story
        print(graph.to_dot())   # Graphviz visualization
    
    Returns (result, graph).
    """
    if not callable(fn):
        raise TypeError("@trace only works on functions, friend.")

    sig = inspect.signature(fn)

    def wrapper(*args, **kwargs):
        graph = Graph(fn.__name__)

        import builtins
        originals = {'len': builtins.len, 'range': builtins.range}

        def sneaky_len(obj):
            result = originals['len'](obj)
            graph.op("len", [], result, label=f"len(…)={result}")
            return result

        def sneaky_range(*a):
            result = originals['range'](*a)
            graph.op("range", [], list(result), label=f"range{a}")
            return originals['range'](*a)

        builtins.len = sneaky_len
        builtins.range = sneaky_range

        try:
            # bind args to real parameter names
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()

            wrapped = {
                name: _wrap(val, name, graph)
                for name, val in bound.arguments.items()
            }

            # call function with wrapped args in correct order
            new_args = []
            new_kwargs = {}
            for name, param in sig.parameters.items():
                if name in wrapped:
                    if param.kind in (
                        inspect.Parameter.POSITIONAL_ONLY,
                        inspect.Parameter.POSITIONAL_OR_KEYWORD,
                    ):
                        new_args.append(wrapped[name])
                    else:
                        new_kwargs[name] = wrapped[name]

            raw_result = fn(*new_args, **new_kwargs)

            # track which nodes are outputs
            graph.outputs = _collect_output_nodes(raw_result)

            return _unwrap(raw_result), graph

        except Exception as e:
            raise RuntimeError(f"Traced function '{fn.__name__}' exploded") from e

        finally:
            builtins.len = originals['len']
            builtins.range = originals['range']

    wrapper.__name__ = fn.__name__
    wrapper.__doc__ = fn.__doc__
    wrapper.__annotations__ = getattr(fn, '__annotations__', {})
    wrapper.__wrapped__ = fn
    return wrapper


# ════════════════════════════════════════════════════════════════════════════
#  Convenience
# ════════════════════════════════════════════════════════════════════════════

def visualize(graph: Graph, filename: str = None, mode: str = "dot", **kwargs) -> str:
    """
    Get a visualization of the graph.
    
    mode: "dot" (Graphviz), "story" (text narrative), "summary" (compact text)
    """
    if mode == "story":
        text = graph.explain()
    elif mode == "summary":
        text = graph.summary()
    else:
        text = graph.to_dot(**kwargs)

    if filename:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(text)

    return text


__version__ = "0.3.0"
__all__ = ["Node", "Graph", "TracedValue", "trace", "visualize"]

# You're still reading source code? Respect.
