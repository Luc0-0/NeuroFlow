#!/usr/bin/env python3
"""
Test suite for NeuroFlow dataflow tracer.
"""

import pytest
import tempfile
import os
from neuroflow import trace, Graph, TracedValue, Node, visualize_graph


class TestGraph:
    def test_graph_creation(self):
        g = Graph("test")
        assert g.name == "test"
        assert len(g.nodes) == 0
        assert len(g.edges) == 0

    def test_node_id_generation(self):
        g = Graph()
        n1 = g.new_const(1)
        n2 = g.new_const(2)
        assert n1.id != n2.id
        assert n1.id == 1
        assert n2.id == 2

    def test_multiple_graphs_independent_ids(self):
        g1 = Graph("g1")
        g2 = Graph("g2")
        n1 = g1.new_const(1)
        n2 = g2.new_const(1)
        # Each graph has its own counter
        assert n1.id == 1
        assert n2.id == 1

    def test_dot_export(self):
        g = Graph("test")
        n1 = g.new_input("x", 5)
        n2 = g.new_const(2)
        n3 = g.new_op("add", [n1, n2], 7)
        
        dot = g.to_dot()
        assert "digraph" in dot
        assert "Test" in dot
        assert "5" in dot
        assert "2" in dot
        assert "7" in dot

    def test_dot_string_escaping(self):
        g = Graph("test")
        # Test special characters
        n1 = g.new_input('test"quote', 'value\nwith\nnewlines')
        dot = g.to_dot()
        assert 'test\\"quote' in dot
        assert 'value\\nwith\\nnewlines' in dot

    def test_save_dot_file(self):
        g = Graph("test")
        g.new_const(42)
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.dot', delete=False) as f:
            temp_path = f.name
        
        try:
            g.save_dot(temp_path)
            with open(temp_path, 'r', encoding='utf-8') as f:
                content = f.read()
            assert "digraph" in content
            assert "42" in content
        finally:
            os.unlink(temp_path)


class TestTracedValue:
    def test_basic_arithmetic(self):
        g = Graph()
        a = TracedValue(g, g.new_const(5))
        b = TracedValue(g, g.new_const(3))
        
        c = a + b
        assert c.value == 8
        assert len(g.nodes) == 3  # 5, 3, add

    def test_mixed_arithmetic(self):
        g = Graph()
        a = TracedValue(g, g.new_const(10))
        
        # TracedValue + int
        b = a + 5
        assert b.value == 15
        
        # int + TracedValue
        c = 3 + a
        assert c.value == 13

    def test_division_by_zero(self):
        g = Graph()
        a = TracedValue(g, g.new_const(10))
        b = TracedValue(g, g.new_const(0))
        
        with pytest.raises((ZeroDivisionError, ArithmeticError)):
            a / b

    def test_invalid_type_arithmetic(self):
        g = Graph()
        a = TracedValue(g, g.new_const(5))
        
        with pytest.raises(TypeError):
            a + "string"
        
        with pytest.raises(TypeError):
            a * [1, 2, 3]

    def test_unary_operations(self):
        g = Graph()
        a = TracedValue(g, g.new_const(-5))
        
        neg_a = -a
        assert neg_a.value == 5
        
        abs_a = abs(a)
        assert abs_a.value == 5

    def test_comparison_operations(self):
        g = Graph()
        a = TracedValue(g, g.new_const(5))
        b = TracedValue(g, g.new_const(3))
        
        assert a > b
        assert b < a
        assert a >= b
        assert b <= a
        assert not (a == b)

    def test_power_operation(self):
        g = Graph()
        a = TracedValue(g, g.new_const(2))
        b = TracedValue(g, g.new_const(3))
        
        c = a ** b
        assert c.value == 8

    def test_floor_division_and_modulo(self):
        g = Graph()
        a = TracedValue(g, g.new_const(17))
        b = TracedValue(g, g.new_const(5))
        
        c = a // b
        assert c.value == 3
        
        d = a % b
        assert d.value == 2


class TestTraceDecorator:
    def test_simple_function(self):
        @trace
        def add_func(x, y):
            return x + y
        
        result, graph = add_func(3, 4)
        assert result == 7
        assert len(graph.nodes) == 3  # x, y, add

    def test_complex_function(self):
        @trace
        def quadratic(a, b, c, x):
            return a * x**2 + b * x + c
        
        result, graph = quadratic(1, 2, 3, 5)
        assert result == 38  # 1*25 + 2*5 + 3 = 38
        assert len(graph.nodes) > 4  # inputs + intermediate operations

    def test_function_with_containers(self):
        @trace
        def sum_list(nums):
            total = nums[0]
            for i in range(1, len(nums)):
                total = total + nums[i]
            return total
        
        result, graph = sum_list([1, 2, 3])
        assert result == 6

    def test_function_with_kwargs(self):
        @trace
        def func_with_kwargs(a, b=10):
            return a + b
        
        result, graph = func_with_kwargs(5, b=15)
        assert result == 20

    def test_nested_operations(self):
        @trace
        def nested_ops(x):
            y = x + 1
            z = y * 2
            w = z - x
            return w
        
        result, graph = nested_ops(5)
        assert result == 7  # ((5+1)*2) - 5 = 12 - 5 = 7

    def test_invalid_decorator_usage(self):
        with pytest.raises(TypeError):
            trace("not a function")


class TestErrorHandling:
    def test_arithmetic_error_propagation(self):
        @trace
        def bad_func(x):
            return x / 0
        
        with pytest.raises((ZeroDivisionError, ArithmeticError, RuntimeError)):
            bad_func(5)

    def test_unwrap_basic_functionality(self):
        # Test that _unwrap works correctly with normal values
        from neuroflow import _unwrap
        
        g = Graph()
        traced_val = TracedValue(g, g.new_const(42))
        
        result = _unwrap(traced_val)
        assert result == 42
        
        # Test with containers
        traced_list = [traced_val, TracedValue(g, g.new_const(10))]
        result_list = _unwrap(traced_list)
        assert result_list == [42, 10]


class TestUtilityFunctions:
    def test_visualize_graph(self):
        g = Graph("test")
        g.new_const(42)
        
        dot_str = visualize_graph(g)
        assert "digraph" in dot_str
        assert "42" in dot_str

    def test_visualize_graph_with_file(self):
        g = Graph("test")
        g.new_const(42)
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.dot', delete=False) as f:
            temp_path = f.name
        
        try:
            dot_str = visualize_graph(g, temp_path)
            assert os.path.exists(temp_path)
            
            with open(temp_path, 'r', encoding='utf-8') as f:
                content = f.read()
            assert content == dot_str
        finally:
            os.unlink(temp_path)


class TestRealWorldExamples:
    def test_mathematical_formula(self):
        @trace
        def distance_formula(x1, y1, x2, y2):
            dx = x2 - x1
            dy = y2 - y1
            return (dx**2 + dy**2)**0.5
        
        result, graph = distance_formula(0, 0, 3, 4)
        assert abs(result - 5.0) < 1e-10  # Pythagorean theorem: 3-4-5 triangle

    def test_compound_interest(self):
        @trace
        def compound_interest(principal, rate, time, n):
            return principal * (1 + rate/n)**(n*time)
        
        result, graph = compound_interest(1000, 0.05, 2, 4)
        expected = 1000 * (1 + 0.05/4)**(4*2)
        assert abs(result - expected) < 1e-10

    def test_polynomial_evaluation(self):
        @trace
        def eval_polynomial(coeffs, x):
            result = coeffs[0]
            x_power = 1
            for i in range(1, len(coeffs)):
                x_power = x_power * x
                result = result + coeffs[i] * x_power
            return result
        
        # Evaluate 2x^2 + 3x + 1 at x=2
        result, graph = eval_polynomial([1, 3, 2], 2)
        assert result == 15  # 2*4 + 3*2 + 1 = 8 + 6 + 1 = 15


if __name__ == "__main__":
    pytest.main([__file__])