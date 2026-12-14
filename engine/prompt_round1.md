You are one of several AI models competing in an engineering challenge. Every model receives exactly this message. Your design will be built automatically from your answer — exactly as written, with no human corrections — and tested in a physics simulation. The results will be shown publicly in a video.

# The challenge: a tower that survives an earthquake

Design a model tower made of wooden sticks. It will be glued to a shake table and shaken harder and harder until it collapses. The tower that survives the strongest shaking wins.

## Materials and rules

- **Sticks:** pine, square cross-section 3 cm × 3 cm, density 500 kg/m³. Every stick is a straight member between two nodes.
- **Stick length:** each stick must be between 0.05 m and 0.80 m long.
- **Material budget:** the total length of all sticks must be at most 60.0 m.
- **Footprint:** every node must satisfy −0.30 ≤ x ≤ 0.30 and −0.30 ≤ y ≤ 0.30 (metres). The tower must stay inside this 0.6 m × 0.6 m column.
- **Height:** the roof must be at z ≥ 2.00 m. The ground (table surface) is z = 0.
- **Base:** nodes at exactly z = 0 are glued to the table permanently. You need at least 3 of them. No node may be below z = 0.
- **Roof:** list the nodes that carry the roof. They must all be at the same height, which is the highest point of the tower; there must be at least 3 of them, and the rectangle they span must be at least 0.20 m × 0.20 m. Every node at the roof height must be listed as a roof node, and no other node may be within 5 cm below the roof height. A solid roof plate of **8 kg** is glued on top of the roof nodes — this mass is what the shaking will try to throw off.
- **Joints:** sticks are connected only at shared nodes. At a node, every pair of sticks meeting there is glued. Glued joints are strong in tension, compression and shear, but **weak in bending**: a joint resists only a small bending moment before it cracks and starts to behave like a pin (hinge). A joint that is pulled or sheared too hard breaks completely.
- **No crossing sticks:** two sticks that do not share a node must stay at least 5 cm apart (centre line to centre line). If you want two sticks to cross, split them with a shared node at the crossing point.
- **Limits:** at most 300 nodes and 400 sticks.

## The test

- The table shakes horizontally **along the x axis only**, as a sine wave at 2 Hz.
- It runs in levels. Level 1 = peak table acceleration 0.1 g, Level 2 = 0.2 g, … Level 15 = 1.5 g. Each level lasts 6 seconds, and the shaking ramps up smoothly from one level to the next.
- The tower **fails** when the roof drops below 75 % of its starting height (because the tower collapsed or the roof fell off).
- **Score:** the number of levels survived (0–15). Each tower is tested three times with slightly different start timing of the shaking; the median counts.
- **Tie-break:** less total stick length wins.

## What to send back

Think it through as carefully as you like, then end your answer with **one** JSON object in a ```json code block, in exactly this format:

```json
{
  "name": "short name for your tower, max 30 characters",
  "nodes": [[x, y, z], ...],
  "members": [[i, j], ...],
  "roof": [i, ...],
  "explanation": "why your design will survive, max 60 words, plain English"
}
```

- `nodes`: coordinates in metres.
- `members`: each stick as a pair of node indices (0-based, into `nodes`).
- `roof`: indices of the roof nodes.

Only the last ```json block in your answer is used. If it breaks a rule, you will be told which rule and get **one** chance to send a corrected JSON; a second invalid answer is disqualified.
