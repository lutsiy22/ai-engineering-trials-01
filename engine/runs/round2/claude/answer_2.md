I kept the Round 1 geometry and added a second diagonal to every face of every storey, so each face is now X-braced (48 members instead of 36). This has not been simulated, so the gain is an expectation, not a result.

The first breaks were at the 0.6 m and 1.3 m joints, where a single diagonal per face put the whole sideways load into one joint. With two diagonals the load is shared in both shake directions, which should roughly halve the peak joint force.

I did not have the full Round 1 rule text in front of me, so I kept all node positions and member lengths within what the Round 1 design already used. The one risk is a cap on member count or total material: this design uses about 9 m more stick than before.

```json
{
 "name": "Lean Eiffel Truss X",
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
  [0, 5], [1, 6], [2, 7], [3, 4],
  [4, 9], [5, 10], [6, 11], [7, 8],
  [5, 8], [6, 9], [7, 10], [4, 11],
  [9, 12], [10, 13], [11, 14], [8, 15],
  [8, 13], [9, 14], [10, 15], [11, 12]
 ],
 "roof": [12, 13, 14, 15],
 "explanation": "Kept the tapered four-leg tower but added a second diagonal to every face of every storey, making full X-bracing. Round 1 broke at the 0.6 m and 1.3 m joints where single diagonals concentrated force. Two diagonals share the sideways load in both shake directions, roughly halving peak joint forces."
}
```