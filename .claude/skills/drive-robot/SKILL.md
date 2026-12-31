---
name: drive-robot
description: Use when driving the humanoid robot with look and move, especially to push a ball through a door. Measured movement numbers and a push recipe.
---
# How this body really moves (from 11 logged runs)
Numbers are typical values.
## Walking
- forward=0.3: about 0.17 m/s. 0.4: 0.3 m/s. 0.5: 0.4 m/s. 0.8: 0.6-0.7 m/s.
- forward=0.2, or about 1 s bursts: often only 0-0.2 m.
- Walking veers RIGHT: at 0.4 for 5-6 s, about 15-22 deg and 0.2-0.35 m.
- Fix: add turn=+0.1 at 0.4-0.5 (net 4-7 deg left).
- At 0.6, turn=+0.08 overcorrects (13-18 deg left).
- A negative turn while walking makes it much worse (-0.08 gave -42 deg).
- Backward -0.35/-0.4: 0.3 m/s, nearly straight (0-4 deg). Most reliable move.
## Turning (turn=0.8, either way; it also drifts up to 0.2 m)
- 1 s: about 10-25 deg. 2 s: 45 (27-67). 3 s: 75. 6 s: 145.
- turn 0.5 or less for under 1.5 s: only 1-7 deg. Useless except as a tiny trim.
- turn=0.6 for 1.2-2 s: 3-23 deg.
## Sidestep
- left=0.2 or 0.3 usually does NOTHING. Use 0.4.
- left=+0.4 (goes left): 2 s 0.3 m, 3 s 0.55 m, 6 s 1.0-1.4 m. Little turning.
- left=-0.4 (goes right): 2.5 s 0.65 m, 4 s 1.1 m. Also turns 13-30 deg right.
## Seeing and bumping
- The camera cannot see near your feet. A missing ball is often just below you.
- To find it, back up 0.8-1.3 m (forward=-0.4 for 3-4 s), then turn and scan.
- Moved much less than commanded = blocked. Back off; do not push harder.
# Recipe: ball through a door
1. Scan with turn 0.8 for 2 s and look, until you have seen both ball and door.
2. Go to a spot behind the ball, on the far side from the door, with room to spare.
   Walk wide of the ball; touching it on the way sends it off.
3. Back up until ball and doorway are both in view.
4. Line up: ball centred in front of the doorway's middle.
   Fix sideways error with left=+/-0.4, then re-aim with turn=0.8.
5. Push once: forward=0.4, turn=0.1 for 4-5 s. No tiny taps.
6. Back up 0.8-1.3 m and look. The ball keeps rolling during later moves.
   One push has moved it 1.2 to over 3 m in total.
7. Repeat 3-6. Near the door, check the line, then push for 5 s.
8. Confirm: see the ball beyond the door frame. If unsure, back up and look again.
- Missed? You probably passed it on its right (veer), so look to your left.
# If the ball is at a wall or in a corner
- Do not nudge gently; many small pokes barely moved it.
- What freed it once: a fast angled kick, forward=0.8, left=0.2 for 2.5-3 s.
- A sidestep into the ball (left=-0.4 for 3 s) swept it about 1 m into a doorway.
- After each try, back up and look.
# What worked vs failed (ball: 3 runs won, 2 lost)
- Clean wins (2): lined up with the door, pushed 4-5 s, backed up, lined up again.
  One of them needed only 2 pushes.
- Losses (2): a push off line sent the ball to a wall or corner; fine moves failed.
  They also walked past the ball, tried small sidesteps that did nothing,
  and chained several blind moves without a look.
- Third win: got stuck too; escaped after many tries with fast kicks and a sweep.
# Other tasks (duck and gift box runs)
- Search: full turn in one room, then go through the door and peek behind furniture.
- Stop in front of a thing: forward=0.3, turn=0.2 for 1-1.5 s, look each time.
