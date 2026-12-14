**Design: a tapered, fully triangulated four-leg truss, 21.4 m of stick.**

Because glued joints crack into hinges under small bending, the tower is designed to stand as a pure pin-jointed truss, with every stick carrying only push or pull.

- **Shape:** four legs start at the full 0.6 m footprint corners for maximum resistance to tipping, then narrow to 0.4 m at z = 0.6, and 0.3 m at z = 1.3 and at the roof (z = 2.0). The wide base sits where the overturning moment is largest.
- **Bracing:** every face of every storey has one diagonal, arranged cyclically around the tower and zig-zagging up each face. Together with a square ring at each level, this makes each storey rigid even if every joint behaves as a hinge.
- **Weight:** 36 sticks, about 9.6 kg of wood, so the tower's own inertia adds little to the load from the 8 kg roof.
- **Forces:** by my estimate, at 1.5 g the largest stick force is about 300–350 N, which is small for a 3 cm × 3 cm pine stick. The joint strength is not given, so this is the main unknown.
- **Stiffness:** the truss should vibrate at roughly 30 Hz or more, well away from the 2 Hz shaking, so there is no resonance.
- **Rule checks:** the longest stick is 0.787 m (limit 0.80 m), the shortest is 0.30 m, and non-touching sticks are at least about 0.2 m apart. The roof nodes span 0.30 m × 0.30 m.

```json
{
  "name": "Lean Eiffel Truss",
  "nodes": [
    [-0.3, -0.3, 0.0],
    [0.3, -0.3, 0.0],
    [0.3, 0.3, 0.0],
    [-0.3, 0.3, 0.0],
    [-0.2, -0.2, 0.6],
    [0.2, -0.2, 0.6],
    [0.2, 0.2, 0.6],
    [-0.2, 0.2, 0.6],
    [-0.15, -0.15, 1.3],
    [0.15, -0.15, 1.3],
    [0.15, 0.15, 1.3],
    [-0.15, 0.15, 1.3],
    [-0.15, -0.15, 2.0],
    [0.15, -0.15, 2.0],
    [0.15, 0.15, 2.0],
    [-0.15, 0.15, 2.0]
  ],
  "members": [
    [0, 4], [1, 5], [2, 6], [3, 7],
    [4, 8], [5, 9], [6, 10], [7, 11],
    [8, 12], [9, 13], [10, 14], [11, 15],
    [4, 5], [5, 6], [6, 7], [7, 4],
    [8, 9], [9, 10], [10, 11], [11, 8],
    [12, 13], [13, 14], [14, 15], [15, 12],
    [1, 4], [2, 5], [3, 6], [0, 7],
    [4, 9], [5, 10], [6, 11], [7, 8],
    [9, 12], [10, 13], [11, 14], [8, 15]
  ],
  "roof": [12, 13, 14, 15],
  "explanation": "Four legs spread to the full footprint and taper upward like the Eiffel Tower. Every face of every storey is a triangle, so the tower stays rigid even when joints act as hinges. Sticks only push or pull. It is light, very stiff, far from the 2 Hz shaking, and forces stay small."
}
```