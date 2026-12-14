"""Step 4 check: recompute every number and answer of the fractions example (course.md, mock-exam-answers.md).

Run: python3 checks_writer.py   (exit 0 when every check passes; needs sympy)."""
import sys
from sympy import Rational as Q, lcm, ilcm

fails = []


def check(name, got, want):
    if got != want:
        fails.append(f"{name}: got {got}, expected {want}")


# prerequisites
check("P1", Q(3, 8), Q(3, 8))
check("P2 lcm(4,6)", ilcm(4, 6), 12)
check("P3 2/3 = ?/12", Q(2, 3) * 12, 8)
check("A.1 (1)", Q(5, 6), Q(5, 6))
check("A.2 (1) lcm(3,5)", ilcm(3, 5), 15)
check("A.2 (2) lcm(6,8)", ilcm(6, 8), 24)
check("A.3 (1) 3/4 = ?/12", Q(3, 4) * 12, 9)
check("A.3 (2) 5/6 = 10/?", Q(5, 6) * 12, 10)
# quiz
check("Q1", Q(2, 7) + Q(3, 7), Q(5, 7))
check("Q2", Q(1, 2), Q(3, 6))
check("Q3", Q(1, 3) + Q(1, 4), Q(7, 12))
check("Q4 false claim", Q(1, 4) + Q(1, 5) == Q(2, 9), False)
check("Q4 2/9 < 1/4", Q(2, 9) < Q(1, 4), True)
check("Q4 right sum", Q(1, 4) + Q(1, 5), Q(9, 20))
check("Q5", Q(1, 4) + Q(1, 12), Q(1, 3))
# worked examples and exercises
check("notion 1: 2/8+3/8", Q(2, 8) + Q(3, 8), Q(5, 8))
check("notion 2: 1/2+1/5", Q(1, 2) + Q(1, 5), Q(7, 10))
check("notion 3: 3/6 -> 1/2", Q(3, 6), Q(1, 2))
check("notion 3 pitfall: 6/12 != 3/12", Q(6, 12) == Q(3, 12), False)
check("ex1", Q(1, 2) + Q(1, 4), Q(3, 4))
check("ex2 example", Q(1, 3) + Q(1, 6), Q(1, 2))
check("ex2a", Q(1, 2) + Q(1, 8), Q(5, 8))
check("ex2b", Q(1, 3) + Q(1, 12), Q(5, 12))
check("ex3", Q(2, 3) + Q(1, 6), Q(5, 6))
check("ex3 minutes", Q(5, 6) * 60, 50)
check("ex4", Q(3, 4) + Q(2, 3), Q(17, 12))
check("ex5 3/5+1/10", Q(3, 5) + Q(1, 10), Q(7, 10))
check("ex5 wrong result", Q(4, 10), Q(2, 5))
check("ex6a", Q(2, 5) + Q(1, 5), Q(3, 5))
check("ex6b", Q(5, 8) + Q(1, 4), Q(7, 8))
check("ex6b false claim", Q(5, 8) + Q(1, 4) == Q(6, 12), False)
check("ex6c", Q(1, 2) + Q(2, 5), Q(9, 10))
check("ex6d", Q(7, 8) + Q(1, 4), Q(9, 8))
check("ex6d > 1", Q(9, 8) > 1, True)
# mock exam
marks = [2, 2, 3, 3, 3, 3, 4]
check("mock exam total", sum(marks), 20)
check("mock Q1", Q(2, 7) + Q(3, 7), Q(5, 7))
check("mock Q2 3/4 = ?/20", Q(3, 4) * 20, 15)
check("mock Q3", Q(1, 3) + Q(1, 4), Q(7, 12))
check("mock Q4", Q(3, 5) + Q(1, 2), Q(11, 10))
check("mock Q5 false claim", Q(3, 8) + Q(1, 4) == Q(4, 12), False)
check("mock Q5", Q(3, 8) + Q(1, 4), Q(5, 8))
check("mock Q6", Q(2, 3) + Q(3, 4), Q(17, 12))
check("mock Q6 mixed", 17 - 12, 5)
check("mock Q7", Q(2, 5) + Q(1, 4), Q(13, 20))
check("mock Q7 > 1/2", Q(13, 20) > Q(1, 2), True)

if fails:
    print("CHECKS FAILED:\n  " + "\n  ".join(fails))
    sys.exit(1)
print("checks: ok")
