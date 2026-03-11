#!/usr/bin/env python3
"""quantum_sim - Quantum circuit simulator (statevector, gates, measurement).

Usage: python quantum_sim.py [--demo]
"""
import sys, math, random, cmath

class QuantumState:
    def __init__(self, n_qubits):
        self.n = n_qubits
        self.size = 1 << n_qubits
        self.state = [0+0j] * self.size
        self.state[0] = 1+0j  # |00...0>

    def apply_gate(self, gate, target, control=None):
        """Apply 2x2 gate to target qubit, optionally controlled."""
        new = [0+0j] * self.size
        for i in range(self.size):
            bit = (i >> target) & 1
            if control is not None and not ((i >> control) & 1):
                new[i] += self.state[i]
                continue
            i_flipped = i ^ (1 << target)
            if bit == 0:
                new[i] += gate[0][0] * self.state[i] + gate[0][1] * self.state[i_flipped]
                new[i_flipped] += gate[1][0] * self.state[i] + gate[1][1] * self.state[i_flipped]
            # bit==1 already handled by the flipped case
        self.state = new

    def measure(self, qubit=None):
        """Measure a qubit (or all). Collapses state."""
        probs = [abs(a)**2 for a in self.state]
        if qubit is None:
            r = random.random(); cumul = 0
            for i, p in enumerate(probs):
                cumul += p
                if r <= cumul:
                    self.state = [0+0j]*self.size
                    self.state[i] = 1+0j
                    return format(i, f'0{self.n}b')
        # Measure single qubit
        p0 = sum(p for i,p in enumerate(probs) if not (i>>qubit)&1)
        result = 0 if random.random() < p0 else 1
        # Collapse
        norm = math.sqrt(p0 if result==0 else 1-p0)
        for i in range(self.size):
            if ((i>>qubit)&1) != result:
                self.state[i] = 0
            elif norm > 1e-15:
                self.state[i] /= norm
        return result

    def probabilities(self):
        return {format(i, f'0{self.n}b'): abs(a)**2 for i,a in enumerate(self.state) if abs(a)>1e-10}

# Standard gates
H = [[1/math.sqrt(2), 1/math.sqrt(2)], [1/math.sqrt(2), -1/math.sqrt(2)]]
X = [[0, 1], [1, 0]]
Z = [[1, 0], [0, -1]]
S = [[1, 0], [0, 1j]]
T = [[1, 0], [0, cmath.exp(1j*math.pi/4)]]
IDENT = [[1, 0], [0, 1]]

def Rz(theta):
    return [[cmath.exp(-1j*theta/2), 0], [0, cmath.exp(1j*theta/2)]]

class Circuit:
    def __init__(self, n_qubits):
        self.n = n_qubits
        self.ops = []

    def h(self, q): self.ops.append(('gate', H, q, None)); return self
    def x(self, q): self.ops.append(('gate', X, q, None)); return self
    def z(self, q): self.ops.append(('gate', Z, q, None)); return self
    def cx(self, c, t): self.ops.append(('gate', X, t, c)); return self
    def cz(self, c, t): self.ops.append(('gate', Z, t, c)); return self
    def rz(self, q, theta): self.ops.append(('gate', Rz(theta), q, None)); return self
    def measure(self, q=None): self.ops.append(('measure', q)); return self

    def run(self, shots=1):
        results = []
        for _ in range(shots):
            qs = QuantumState(self.n)
            for op in self.ops:
                if op[0] == 'gate':
                    qs.apply_gate(op[1], op[2], op[3])
                elif op[0] == 'measure':
                    qs.measure(op[1])
            results.append(qs)
        return results

    def sample(self, shots=1000):
        counts = {}
        for _ in range(shots):
            qs = QuantumState(self.n)
            for op in self.ops:
                if op[0] == 'gate':
                    qs.apply_gate(op[1], op[2], op[3])
            result = qs.measure()
            counts[result] = counts.get(result, 0) + 1
        return counts

def main():
    print("=== Quantum Circuit Simulator ===\n")

    # Bell state: H(0), CNOT(0,1) -> (|00>+|11>)/√2
    print("Bell state |Φ+>:")
    qc = Circuit(2).h(0).cx(0, 1)
    states = qc.run(1)
    print(f"  Probabilities: {states[0].probabilities()}")
    counts = qc.sample(1000)
    print(f"  Samples (1000): {counts}")

    # GHZ state: H(0), CNOT(0,1), CNOT(0,2)
    print(f"\nGHZ state (3 qubits):")
    ghz = Circuit(3).h(0).cx(0,1).cx(0,2)
    print(f"  Probabilities: {ghz.run(1)[0].probabilities()}")
    print(f"  Samples: {ghz.sample(1000)}")

    # Deutsch-Jozsa (balanced oracle)
    print(f"\nDeutsch algorithm (balanced f):")
    dj = Circuit(2).x(1).h(0).h(1).cx(0,1).h(0)
    probs = dj.run(1)[0].probabilities()
    print(f"  Probabilities: {probs}")
    result = "balanced" if '1' in list(probs.keys())[0][0] else "constant"
    print(f"  Result: {result}")

    # Superposition
    print(f"\nEqual superposition (3 qubits):")
    sup = Circuit(3).h(0).h(1).h(2)
    print(f"  Probabilities: {sup.run(1)[0].probabilities()}")

if __name__ == "__main__":
    main()
