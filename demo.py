#!/usr/bin/env python3
"""
NeuroFlow Demo - see how your computations actually happen
"""

from neuroflow import trace, visualize


@trace
def quadratic_formula(a, b, c):
    """Solve ax^2 + bx + c = 0 (returns one root)"""
    discriminant = b**2 - 4*a*c
    sqrt_d = discriminant**0.5
    return (-b + sqrt_d) / (2*a)


@trace  
def compound_interest(principal, rate, years):
    """Calculate A = P(1 + r)^t"""
    return principal * (1 + rate)**years


@trace
def pythagorean(a, b):
    """Find hypotenuse: c = sqrt(a^2 + b^2)"""
    return (a**2 + b**2)**0.5


def main():
    print("=" * 60)
    print("  NeuroFlow v0.3 Demo - Now with story mode!")
    print("=" * 60)

    # Demo 1: Pythagorean theorem (simple)
    print("\n" + "-" * 60)
    print("  Example 1: Pythagorean Theorem  (3^2 + 4^2 = 5^2)")
    print("-" * 60)
    
    result, graph = pythagorean(3, 4)
    
    print(f"\nResult: {result}")
    print("\n--- Story Mode (human readable) ---")
    print(graph.explain())
    
    print("\n--- Summary Mode (compact) ---")
    print(graph.summary())
    
    graph.save_dot("pythagorean.dot")
    print("\n[OK] Saved: pythagorean.dot")

    # Demo 2: Quadratic formula (complex)
    print("\n" + "-" * 60)
    print("  Example 2: Quadratic Formula  (x^2 - 5x + 6 = 0)")
    print("-" * 60)
    
    result, graph = quadratic_formula(1, -5, 6)
    
    print(f"\nResult: x = {result}")
    print("\n--- Story Mode ---")
    print(graph.explain())
    
    graph.save_dot("quadratic.dot")
    print("\n[OK] Saved: quadratic.dot")

    # Demo 3: Compound interest
    print("\n" + "-" * 60)
    print("  Example 3: Compound Interest  ($1000 @ 5% for 10 yrs)")
    print("-" * 60)
    
    result, graph = compound_interest(1000, 0.05, 10)
    
    print(f"\nResult: ${result:.2f}")
    print("\n--- Story Mode ---")
    print(graph.explain())
    
    graph.save_dot("compound.dot")
    print("\n[OK] Saved: compound.dot")

    # Show sample DOT output
    print("\n" + "=" * 60)
    print("  Sample DOT output (paste at dreampuf.github.io/GraphvizOnline)")
    print("=" * 60)
    _, g = pythagorean(3, 4)
    print(g.to_dot())


if __name__ == "__main__":
    main()
