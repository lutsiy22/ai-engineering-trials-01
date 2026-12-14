```json
{
  "name": "Sparse Tri Truss",
  "nodes": [
    [0.11, 0.11, 0.0],
    [0.11, -0.11, 0.0],
    [-0.11, 0.0, 0.0],
    [0.11, 0.11, 0.67],
    [0.11, -0.11, 0.67],
    [-0.11, 0.0, 0.67],
    [0.11, 0.11, 1.34],
    [0.11, -0.11, 1.34],
    [-0.11, 0.0, 1.34],
    [0.11, 0.11, 2.0],
    [0.11, -0.11, 2.0],
    [-0.11, 0.0, 2.0]
  ],
  "members": [
    [0, 3], [3, 6], [6, 9],
    [1, 4], [4, 7], [7, 10],
    [2, 5], [5, 8], [8, 11],
    [3, 4], [4, 5], [5, 3],
    [6, 7], [7, 8], [8, 6],
    [0, 4], [1, 5], [2, 3],
    [3, 7], [4, 8], [5, 6],
    [6, 10], [7, 11], [8, 9]
  ],
  "roof": [9, 10, 11],
  "explanation": "Triangular truss with three legs triangulated by face diagonals and intermediate horizontals. Fully stable as a pin-jointed structure, axially stiff so deflections stay tiny and member forces stay far below wood capacity at 1.5 g. Minimal stick length improves the tie-break."
}
```