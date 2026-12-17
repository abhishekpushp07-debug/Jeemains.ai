# Phase 61 bake-off: the same 10-card brief, three drafters

Grounding: **OpenStax University Physics Vol 1 (CC BY 4.0)**. NCERT ncert.nic.in refused: {"ncert.nic.in": "network: SSLError"} (recorded in wc_refusals; never bypassed).
Brief: the 10 ideas below, schema v3, Figure Kit specs (rendered by our code). Bucket p61. Reviewer: score each model (accuracy, depth, exam use, clarity, figure fit; each /10).

| model | cards | $ (10 cards) | $ / card | median core words | cards with script problems |
|---|---|---|---|---|---|
| claude-haiku-5-5 | 10 | $0.1095 | $0.0109 | 106 | 1 |
| gemini-3-flash-preview | 10 | $0.0293 | $0.0029 | 84 | 1 |
| claude-sonnet-5-5 | 10 | $0.2268 | $0.0227 | 103 | 3 |

**Drafting cost alone vs the subject caps** (cards planned: Physics 29 ch × 120, Chemistry 21 × 120, Maths 25 × 120, Biology 32 × 140; the cap also has to pay the checker, fixes, vision samples and gap images):

| subject (cap) | cards | cap $ / card | claude-haiku-5-5 | gemini-3-flash-preview | claude-sonnet-5-5 |
|---|---|---|---|---|---|
| Physics ($18) | 3360 | $0.0054 | $36.62 | $9.74 | $76.27 |
| Chemistry ($16) | 2520 | $0.0063 | $27.47 | $7.31 | $57.20 |
| Maths ($14) | 3000 | $0.0047 | $32.70 | $8.70 | $68.10 |
| Biology ($30) | 4480 | $0.0067 | $48.83 | $12.99 | $101.70 |

Ledger notes: the first Haiku call ($0.0849) spent its 16k max_tokens with no text (max_tokens removed for Claude); the first Sonnet call ($0.2349) was re-run because that change re-keyed its cache (builder error). Both are counted in bucket p61.

## 1. (4.4) Newton's first law and inertia: no net force means constant velocity

### claude-haiku-5-5
**No net force means constant velocity (inertia)**: Velocity changes only when a net external force acts; inertia is an object's resistance to that change, and it grows with mass.

Newton's first law tells us what happens when nothing unbalanced acts on a body. If it is at rest, it stays at rest. If it is moving, it keeps the same speed in the same straight line. We do not need a cause for steady motion. We need a cause for any change in speed or direction, and that cause is a net external force. A sliding book slows down because friction acts on it. Remove the friction and the slowing disappears. The property that resists changes in motion is inertia, and it is measured by mass. A loaded truck is harder to start and stop than a bicycle. Because a zero net force gives zero acceleration, the velocity stays constant. Frames in which this law holds are called inertial frames.

- **formula**: \sum F=0 \Rightarrow \vec v=\text{const}
- **example**: A 0.2 kg puck slides at 3 m/s on a frictionless surface. Net force is 0, so a = 0. Velocity after 10 s is still 3 m/s. Distance covered = vt = 3 × 10 = 30 m.
- **shortcut**: No net force, no change in velocity. Check ΣF first; if it is zero, the speed and direction both stay the same.
- **insight**: A coin on a moving bus lurches forward when the bus brakes. The coin keeps its own motion until a force changes it.
- **trap**: Thinking a moving object needs a continuous force to keep moving. A constant velocity needs zero net force.
- **ncert**: NCERT Physics XI, 4.4 Newton's First Law of Motion

![figure](bakeoff/haiku-01.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "floor", "angle": 0, "rises": "right"}, "ceiling": false, "wall": false, "pulleys": [], "bodies": [{"id": "A", "shape": "block", "label": "m", "on": "surface", "t": 0.5}], "strings": [], "springs": [], "forces": [{"on": "A", "dir": "normal", "label": "N", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "down", "label": "mg", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "right", "label": "v", "kind": "velocity", "len": 1.0, "at": "centre"}], "notes": [{"x": 0.5, "y": 0.92, "text": "ΣF = 0 ⇒ v constant"}]}`
- **script problems**: core 131 words

### gemini-3-flash-preview
**Newton's First Law and Inertia**: A body maintains its state of rest or uniform motion unless a net external force acts on it.

Newton's First Law, or the Law of Inertia, defines the behavior of objects when net force is zero. Inertia is the inherent property of matter that resists changes in motion; more mass means more inertia. If the vector sum of all external forces is zero, an object at rest stays at rest, and an object in motion continues moving at a constant velocity (same speed and straight-line direction). This law establishes the concept of Inertial Reference Frames—frames where this law holds true. It implies that acceleration requires a cause: a net force.

- **formula**: \sum \vec{F} = 0 \implies \vec{v} = \text{const}
- **example**: A 2 kg book lies on a table. The downward gravitational force (19.6 N) is exactly balanced by the upward normal force (19.6 N) from the table. Since the net force is 0 N, the book remains stationary. If you slide it at 1 m/s on a frictionless surface, it would never stop.
- **shortcut**: No acceleration always means the net force is zero.
- **insight**: Inertia is like 'motion-laziness'. Objects just want to keep doing exactly what they are already doing.
- **trap**: Believing a force is needed to keep an object moving. Force is only needed to change its velocity.
- **ncert**: NCERT Physics XI, 4.4 Newton's First Law

![figure](bakeoff/gemini-01.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "shape": "block", "label": "m", "on": "surface", "t": 0.5}], "forces": [{"on": "A", "dir": "down", "label": "mg", "kind": "force"}, {"on": "A", "dir": "normal", "label": "N", "kind": "force"}, {"on": "A", "dir": "right", "label": "v", "kind": "velocity", "len": 0.8}], "notes": [{"x": 0.5, "y": 0.8, "text": "v is constant if N = mg"}]}`

### claude-sonnet-5-5
**No net force means constant velocity (first law)**: A body keeps its state of rest or uniform straight-line motion until a net external force acts on it. Inertia is this reluctance to change, and mass measures it.

Newton's first law says that if the vector sum of external forces on a body is zero, its velocity does not change. Rest is just the case of zero velocity. Objects seem to stop on their own only because friction and air drag act on them. Inertia is the property of resisting any change in speed or direction, and a body's mass measures it: a loaded truck is harder to start or stop than a bicycle. The law also defines inertial frames, which are frames in which it holds. Any frame moving at constant velocity relative to an inertial frame is also inertial.

- **formula**: \vec F=0 \Rightarrow \vec v=\text{const}
- **example**: A 2 kg trolley glides at 3 m/s on a frictionless track, so the net horizontal force is 0. Its acceleration is a = F/m = 0. After 10 s the speed is still 3 m/s, and the distance covered is 3 × 10 = 30 m. No force is needed to keep it moving.
- **shortcut**: Net force zero means a = 0, which means rest or uniform motion in a straight line. Constant speed on a curve still needs a net force, because the direction changes.
- **insight**: A hockey puck on smooth ice drifts almost forever. Each smoother surface makes it slide farther, so the slowing is due to friction, not to the nature of motion.
- **trap**: Thinking a force is needed to keep a body moving. A force is needed only to change its velocity.
- **ncert**: NCERT Physics XI, 4.4 Newton's First Law of Motion

![figure](bakeoff/sonnet-01.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "shape": "block", "label": "m", "on": "surface", "t": 0.5}], "forces": [{"on": "A", "dir": "down", "label": "mg", "kind": "force", "at": "centre"}, {"on": "A", "dir": "normal", "label": "N", "kind": "force", "at": "contact"}, {"on": "A", "dir": "right", "label": "v", "kind": "velocity", "len": 1.2, "at": "centre"}], "notes": [{"x": 0.5, "y": 0.9, "text": "N = mg, net force = 0"}]}`
- **script problems**: gist 161 chars; copied 12+ words: frame moving at constant velocity relative to an inertial frame is also

## 2. (4.5) Newton's second law as F = dp/dt and F = ma

### claude-haiku-5-5
**Newton's second law: F = dp/dt, so F = ma**: Net force equals the rate of change of momentum; for constant mass this becomes F = ma, with acceleration along the net force.

Momentum is the product of mass and velocity, p = mv. Newton's second law says the net force equals how fast momentum changes with time. When the mass stays constant, dp/dt = m(dv/dt), which is ma. Both force and acceleration are vectors, so each component obeys F = ma on its own axis. The acceleration points the same way as the net force, never the same way as the velocity alone. The SI unit of force is the newton, which equals 1 kg m/s². Standard case: a block pushed along a floor. Only the net force, after friction and other forces are subtracted, determines its acceleration.

- **formula**: F=\frac{dp}{dt}=ma
- **example**: A 5 kg block is pushed by a net force of 20 N from rest. a = F/m = 20/5 = 4 m/s². After 3 s, v = at = 4 × 3 = 12 m/s, in the direction of the net force.
- **shortcut**: Always use net force in F = ma. Resolve forces into components, then apply the equation along each axis separately.
- **insight**: Doubling the mass while keeping the push the same halves the acceleration. Heavy things are hard to speed up because they resist change.
- **trap**: Putting the applied force into F = ma when friction also acts. Use the net force only.
- **ncert**: NCERT Physics XI, 4.5 Newton's Second Law of Motion

![figure](bakeoff/haiku-02.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "floor", "angle": 0, "rises": "right"}, "ceiling": false, "wall": false, "pulleys": [], "bodies": [{"id": "A", "shape": "block", "label": "m", "on": "surface", "t": 0.5}], "strings": [], "springs": [], "forces": [{"on": "A", "dir": "right", "label": "F", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "right", "label": "a", "kind": "accel", "len": 0.6, "at": "centre"}, {"on": "A", "dir": "normal", "label": "N", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "down", "label": "mg", "kind": "force", "len": 1.0, "at": "`

### gemini-3-flash-preview
**Newton's Second Law of Motion**: Force equals the rate of change of momentum, commonly expressed as F = ma.

The second law quantifies force. It states that the net external force acting on a body is proportional to the rate at which its linear momentum (p = mv) changes with time. For a body of constant mass, this simplifies to the product of mass and acceleration. This is a vector relationship, meaning force and acceleration always share the same direction. The SI unit is the Newton (N), defined as the force that gives a 1 kg mass an acceleration of 1 m/s². It is a local law: force at an instant determines acceleration at that same instant.

- **formula**: \vec{F} = \frac{d\vec{p}}{dt} = m\vec{a}
- **example**: A 1500 kg car is traveling at 10 m/s. To stop it in 5 seconds, the required acceleration is a = (0 - 10)/5 = -2 m/s². The net braking force needed is F = 1500 kg × (-2 m/s²) = -3000 N (opposite to motion).
- **shortcut**: Always resolve forces into x and y components: ΣFx = max and ΣFy = may.
- **insight**: Mass acts as a 'buffer'. The larger the mass, the less acceleration you get for the same amount of push.
- **trap**: Forgetting that 'F' in the formula is the resultant (net) force, not just any single applied force.
- **ncert**: NCERT Physics XI, 4.5 Newton's Second Law

![figure](bakeoff/gemini-02.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "B", "shape": "car", "label": "m", "on": "surface", "t": 0.5}], "forces": [{"on": "B", "dir": "right", "label": "F", "kind": "force"}, {"on": "B", "dir": "right", "label": "a", "kind": "accel", "len": 0.6}]}`

### claude-sonnet-5-5
**Force is the rate of change of momentum: F = dp/dt = ma**: The net force on a body equals the rate of change of its momentum. For constant mass this becomes F = ma, with acceleration along the force.

Momentum is p = mv. Newton's second law states that the net external force equals dp/dt, and its direction is the direction of the change in momentum. When the mass is constant, dp/dt = m dv/dt, so F = ma. This is a vector equation, so it is used component by component, for example F_x = ma_x. The unit of force is the newton: 1 N = 1 kg m/s². The law applies in inertial frames and holds for the net force on the body, not for any single force. If the net force is zero, the acceleration is zero, which is the first law.

- **formula**: \vec F=\frac{d\vec p}{dt}=m\vec a
- **example**: A net force of 20 N acts on a 5 kg block initially at rest. Then a = F/m = 20/5 = 4 m/s². After 3 s, v = at = 12 m/s. The momentum change is 5 × 12 = 60 kg m/s, which equals F t = 20 × 3 = 60 N s.
- **shortcut**: Use F = dp/dt when mass varies, as with rockets or sand falling on a belt. Use F = ma for fixed mass.
- **insight**: The same push gives a small acceleration to a heavy cart and a large one to a light cart, because mass is the inertia that opposes acceleration.
- **trap**: Putting a single force, such as the applied push, in F = ma instead of the net force.
- **ncert**: NCERT Physics XI, 4.5 Newton's Second Law of Motion

![figure](bakeoff/sonnet-02.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "shape": "block", "label": "m", "on": "surface", "t": 0.5}], "forces": [{"on": "A", "dir": "right", "label": "F", "kind": "force", "len": 1.3, "at": "centre"}, {"on": "A", "dir": "down", "label": "mg", "kind": "force", "at": "centre"}, {"on": "A", "dir": "normal", "label": "N", "kind": "force", "at": "contact"}, {"on": "A", "dir": "right", "label": "a", "kind": "accel", "len": 0.8, "at": "centre"}], "notes": [{"x": 0.5, "y": 0.9, "text": "F = ma"}]}`

## 3. (4.5) Impulse: force × time equals the change in momentum (catching a ball)

### claude-haiku-5-5
**Impulse: F × Δt equals change in momentum**: A force acting over a time interval changes momentum by the impulse; spreading the stop over longer time lowers the average force.

Impulse is the product of the average force and the time for which it acts. It equals the change in momentum, Δp = m(v − u). The same change in momentum can be produced by a large force for a short time or a small force for a long time. When you catch a fast ball, your hands move backward while it stops. This lengthens the contact time, so the force on your hand is much smaller than it would be if the ball stopped abruptly. Use signed velocities in the change: if the ball reverses direction, its change is larger, not smaller. The result is valid for any force that varies in time, with F_avg taken over the interval.

- **formula**: F_{avg}\,\Delta t=\Delta p=m(v-u)
- **example**: A 0.15 kg ball moving at 20 m/s is caught and stops in 0.05 s. Δp = 0.15 × (0 − 20) = −3 kg m/s, so the magnitude is 3 kg m/s. F_avg = 3/0.05 = 60 N.
- **shortcut**: Impulse equals area under the F–t graph. For a given Δp, F ∝ 1/Δt, so doubling the stopping time halves the force.
- **insight**: Cricket fielders pull their hands back as they catch. The longer stopping time cuts the sting from the ball.
- **trap**: Forgetting the sign of the initial velocity. A ball reversing direction changes momentum by mu + mv, not by just mv.
- **ncert**: NCERT Physics XI, 4.5 Newton's Second Law of Motion

![figure](bakeoff/haiku-03.webp)
- figure spec: `{"family": "graph", "x": {"label": "t (s)", "min": 0, "max": 0.05}, "y": {"label": "F (N)", "min": 0, "max": 100}, "curves": [{"fn": "94.2*sin(pi*x/0.05)", "label": "F(t) during catch"}], "shade": {"fn": "94.2*sin(pi*x/0.05)", "from": 0, "to": 0.05, "label": "area = Δp = 3 kg m/s"}, "points": [], "bars": []}`

### gemini-3-flash-preview
**Impulse and Momentum Change**: Impulse is the total effect of a force acting over time, equal to the change in momentum.

When a large force acts for a very short duration (like a bat hitting a ball), it is called an impulsive force. Impulse is the product of the average force and the time interval. According to the impulse-momentum theorem, this impulse is exactly equal to the change in the body's linear momentum. In practice, to reduce the impact force, one must increase the time over which the momentum change occurs. This is why cricketers pull their hands back while catching a fast-moving ball.

- **formula**: \vec{I} = \vec{F}_{avg} \Delta t = \Delta \vec{p}
- **example**: A 0.15 kg ball moving at 20 m/s is hit back at 20 m/s. The change in momentum is 0.15 × (20 - (-20)) = 6 kg·m/s. If the bat was in contact for 0.01 s, the average force exerted was F = 6 / 0.01 = 600 N.
- **shortcut**: Impulse is the area under the Force-time (F-t) graph.
- **insight**: Cushions and airbags work by stretching out the time of impact, which lowers the peak force hitting you.
- **trap**: Treating momentum as a scalar. If a ball rebounds, the change is p - (-p) = 2p, not zero!
- **ncert**: NCERT Physics XI, 4.5 Newton's Second Law

![figure](bakeoff/gemini-03.webp)
- figure spec: `{"family": "graph", "x": {"label": "t (s)", "min": 0, "max": 2}, "y": {"label": "F (N)", "min": 0, "max": 10}, "curves": [{"fn": "10*exp(-(x-1)**2/0.05)", "label": "Impulsive Force"}], "shade": {"fn": "10*exp(-(x-1)**2/0.05)", "from": 0.5, "to": 1.5, "label": "Area = Impulse"}}`

### claude-sonnet-5-5
**Impulse equals the change in momentum**: Force multiplied by the time it acts (impulse) equals the change in momentum. A longer stopping time gives a smaller average force.

When a large force acts for a very short time, as in a bat hitting a ball, its effect is measured by the impulse J = ∫F dt. Integrating F = dp/dt gives J = Δp = mv − mu. For a given change in momentum, the average force is F = Δp/Δt, so increasing Δt reduces F. This is why a fielder draws the hands back while catching a fast ball, and why cars have air bags and crumple zones. Impulse is a vector, with the direction of the momentum change, and its unit is N s, the same as kg m/s.

- **formula**: J=\int F\,dt=\Delta p=mv-mu
- **example**: A 0.15 kg ball at 20 m/s is caught and stopped. Δp = 0.15 × 20 = 3 kg m/s in magnitude. Stopped in 0.05 s, the average force is 3/0.05 = 60 N. If the hands move back so the stop takes 0.2 s, the force is 3/0.2 = 15 N.
- **shortcut**: Same Δp: F_avg × Δt is fixed, so four times the stopping time means one-fourth the average force.
- **insight**: The area under a force–time graph is the impulse. Spreading the same area over a longer base lowers the peak force.
- **trap**: Thinking the impulse changes with stopping time. Only the average force changes, not the impulse.
- **ncert**: NCERT Physics XI, 4.5 Newton's Second Law of Motion

![figure](bakeoff/sonnet-03.webp)
- figure spec: `{"family": "graph", "x": {"label": "stopping time Δt (s)", "min": 0, "max": 0.3}, "y": {"label": "average force F (N)", "min": 0, "max": 70}, "curves": [{"fn": "3/x", "label": "F = Δp/Δt, Δp = 3 kg m/s"}], "points": [{"x": 0.05, "y": 60, "label": "hands fixed: 60 N"}, {"x": 0.2, "y": 15, "label": "hands drawn back: 15 N"}]}`

## 4. (4.6) Newton's third law: action and reaction act on different bodies

### claude-haiku-5-5
**Action and reaction: equal, opposite, different bodies**: Forces come in pairs: if A pushes B, B pushes A with equal force in the opposite direction; they never cancel because they act on different bodies.

Newton's third law says every force has a partner. When body A pushes body B, B pushes back on A with a force that has the same magnitude and points the opposite way. The two forces lie along the same line. The action and the reaction act on different bodies, so they cannot cancel each other in one body's free-body diagram. Each body accelerates according to the net force on it alone. Both forces are equal, but the accelerations differ when the masses differ. Contact forces, pulls from strings, and gravity between bodies all follow this law.

- **formula**: \vec F_{AB}=-\vec F_{BA}
- **example**: A person pushes a 4 kg box on a frictionless floor with 12 N. The box pushes the person back with 12 N. Box: a = 12/4 = 3 m/s². Person (60 kg): a = 12/60 = 0.2 m/s², opposite direction.
- **shortcut**: Name each force by the bodies: F_AB is the force of A on B. Reaction always has the same magnitude with the reversed direction.
- **insight**: A rocket pushes gas backward and the gas pushes the rocket forward. The thrust is the reaction to the force on the gas.
- **trap**: Saying the action and reaction cancel. They act on different bodies, so each body moves according to its own net force.
- **ncert**: NCERT Physics XI, 4.6 Newton's Third Law of Motion

![figure](bakeoff/haiku-04.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "floor", "angle": 0, "rises": "right"}, "ceiling": false, "wall": false, "pulleys": [], "bodies": [{"id": "A", "shape": "block", "label": "m_A", "on": "surface", "t": 0.35}, {"id": "B", "shape": "block", "label": "m_B", "on": "surface", "t": 0.65}], "strings": [], "springs": [], "forces": [{"on": "A", "dir": "away:B", "label": "F_BA", "kind": "force", "len": 1.0, "at": "contact"}, {"on": "B", "dir": "away:A", "label": "F_AB", "kind": "force", "len": 1.0, "at": "contact"}], "notes": [{"x": 0.5, "y": 0.92, "text": "equal, opposite, on different bodies"`

### gemini-3-flash-preview
**Newton's Third Law of Motion**: Forces exist in pairs: for every action, there is an equal and opposite reaction.

Forces are interactions between two bodies. If body A exerts a force on body B (action), then body B simultaneously exerts an equal and opposite force on body A (reaction). Two vital points: first, these forces occur at the exact same time; second, they always act on different bodies. Because they act on different objects, action and reaction never cancel each other out to produce equilibrium for a single body. There is no cause-effect delay; both forces arise together.

- **formula**: \vec{F}_{AB} = -\vec{F}_{BA}
- **example**: When a person walks, their foot pushes the ground backward (action). The ground pushes the foot forward (reaction) with an equal force. This reaction force is what actually accelerates the person forward.
- **shortcut**: Action and reaction are always of the same nature (e.g., both gravitational or both normal).
- **insight**: You cannot touch something without being touched back just as hard. It's a mutual exchange.
- **trap**: Thinking action and reaction cancel out. They cannot, because they are applied to different objects.
- **ncert**: NCERT Physics XI, 4.6 Newton's Third Law

![figure](bakeoff/gemini-04.webp)
- figure spec: `{"family": "collision", "before": [{"label": "A", "v": "u1", "dir": "right", "size": 1}, {"label": "B", "v": "u2", "dir": "left", "size": 1}], "after": [{"label": "A", "v": "v1", "dir": "left", "size": 1}, {"label": "B", "v": "v2", "dir": "right", "size": 1}]}`

### claude-sonnet-5-5
**Action and reaction act on different bodies**: When A exerts a force on B, B exerts an equal and opposite force on A at the same instant. These two forces never cancel because they act on different bodies.

Newton's third law says that forces always occur in pairs. If body A exerts F_BA on body B, then B exerts F_AB = −F_BA on A. The two forces are equal in magnitude, opposite in direction, act along the same line, are of the same kind, and appear and vanish together. Because each force acts on a different body, they are never added to find the net force on one body. Each body responds to only the force acting on it, so lighter bodies get larger accelerations. The law holds for contact forces, and for gravity too.

- **formula**: \vec F_{AB}=-\vec F_{BA}
- **example**: Skater A (60 kg) pushes skater B (40 kg) with 60 N on smooth ice. B pushes back on A with 60 N. a_B = 60/40 = 1.5 m/s² forward and a_A = 60/60 = 1.0 m/s² backward. The forces are equal but the accelerations are not.
- **shortcut**: To find a pair partner, swap the bodies: 'A on B' becomes 'B on A', with the same type of force and the opposite direction.
- **insight**: A horse pulls the cart and the cart pulls the horse equally. The horse moves ahead because the ground pushes it forward more strongly than the cart pulls back.
- **trap**: Saying action and reaction cancel, so nothing can move. They act on different bodies and cannot cancel.
- **ncert**: NCERT Physics XI, 4.6 Newton's Third Law of Motion

![figure](bakeoff/sonnet-04.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "shape": "block", "label": "A", "on": "surface", "t": 0.35}, {"id": "B", "shape": "block", "label": "B", "on": "surface", "t": 0.65}], "forces": [{"on": "B", "dir": "away:A", "label": "F_BA", "kind": "force", "len": 1.1, "at": "contact"}, {"on": "A", "dir": "away:B", "label": "F_AB", "kind": "force", "len": 1.1, "at": "contact"}], "notes": [{"x": 0.5, "y": 0.9, "text": "equal, opposite, on different bodies"}]}`

## 5. (4.7) Conservation of momentum: recoil of a gun

### claude-haiku-5-5
**Recoil: total momentum stays zero after firing**: With no external horizontal force, gun and bullet gain equal and opposite momenta, so the gun recoils with speed m·v/M.

Consider a gun and bullet at rest before firing. The explosive force inside the barrel acts on both the bullet and the gun. These internal forces are equal and opposite, so the total momentum of the system stays unchanged. Before firing the total is zero, so after firing the bullet's momentum must equal the gun's momentum in magnitude and be opposite in direction. Since the gun is much heavier, it moves backward much more slowly. The law of conservation of momentum applies whenever the net external force on a system is zero. It does not depend on the internal details of how the force was produced.

- **formula**: m_1 v_1 + m_2 v_2 = 0
- **example**: A 4 kg gun fires a 20 g bullet at 400 m/s. Bullet momentum = 0.020 × 400 = 8 kg m/s. Recoil speed V = 8/4 = 2 m/s, backward.
- **shortcut**: Take magnitudes: m_bullet·v_bullet = M·V_gun. Gun recoil is inversely proportional to its mass.
- **insight**: Two skaters pushing off each other glide apart with momenta equal in size. The lighter one moves faster.
- **trap**: Using the bullet's mass in grams without converting to kg, which gives a recoil 1000 times too large.
- **ncert**: NCERT Physics XI, 4.7 Conservation of Momentum

![figure](bakeoff/haiku-05.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "floor", "angle": 0, "rises": "right"}, "ceiling": false, "wall": false, "pulleys": [], "bodies": [{"id": "A", "shape": "block", "label": "M", "on": "surface", "t": 0.3}, {"id": "B", "shape": "ball", "label": "m", "on": "surface", "t": 0.7}], "strings": [], "springs": [], "forces": [{"on": "B", "dir": "right", "label": "v", "kind": "velocity", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "left", "label": "V", "kind": "velocity", "len": 0.5, "at": "centre"}], "notes": []}`

### gemini-3-flash-preview
**Conservation of Linear Momentum**: Total momentum of an isolated system remains constant over time.

In the absence of a net external force, the total vector sum of the linear momenta of all particles in a system is conserved. While internal forces (like collisions or explosions) can transfer momentum between individual parts, they cannot change the system's total momentum because they occur in equal and opposite pairs (3rd Law). This principle is universal, applying to subatomic particles and galactic clusters alike. It is the basis for analyzing recoil, rockets, and collisions.

- **formula**: \sum \vec{p}_{initial} = \sum \vec{p}_{final}
- **example**: A 4 kg gun fires a 0.01 kg bullet at 400 m/s. Initial momentum is 0. By conservation: 4(V) + 0.01(400) = 0. Solving for V gives -1 m/s. The gun recoils at 1 m/s in the opposite direction.
- **shortcut**: For explosions/recoil from rest: m1v1 + m2v2 = 0.
- **insight**: A rocket moves forward not by pushing against air, but by throwing mass (exhaust gas) backward to conserve momentum.
- **trap**: Neglecting external forces like friction. Momentum is only conserved if the net external force is zero.
- **ncert**: NCERT Physics XI, 4.7 Conservation of Momentum

![figure](bakeoff/gemini-05.webp)
- figure spec: `{"family": "collision", "before": [{"label": "m1+m2", "v": "0", "dir": "right", "size": 1.5}], "after": [{"label": "m1", "v": "v1", "dir": "left", "size": 1}, {"label": "m2", "v": "v2", "dir": "right", "size": 0.5}], "notes": [{"x": 0.5, "y": 0.2, "text": "Recoil: Total P = 0"}]}`

### claude-sonnet-5-5
**Momentum is conserved: recoil of a gun**: With no net external force, the total momentum of a system stays constant. A gun and its bullet start at rest, so the gun recoils with momentum equal and opposite to the bullet's.

If the net external force on a system is zero, its total momentum is constant. This follows from the second and third laws, because internal forces occur in equal and opposite pairs and cancel in the sum. For a gun of mass M firing a bullet of mass m at velocity v, the initial momentum is zero, so MV + mv = 0. The recoil velocity is V = −mv/M, opposite to the bullet's and smaller in the ratio m/M. The momenta are equal in size, but the kinetic energies are not, since KE = p²/2m, so the lighter bullet gets far more energy. Chemical energy of the powder supplies this.

- **formula**: MV+mv=0\Rightarrow V=-\frac{mv}{M}
- **example**: A 3 kg gun fires a 0.03 kg bullet at 100 m/s. 3V + 0.03 × 100 = 0 gives V = −1 m/s, so the gun recoils at 1 m/s. Momentum of each is 3 kg m/s. KE of the bullet = ½ × 0.03 × 100² = 150 J, KE of the gun = ½ × 3 × 1² = 1.5 J.
- **shortcut**: Recoil speed ratio V/v = m/M. A heavier gun recoils less, and the speeds are in inverse ratio of masses.
- **insight**: Internal forces trade momentum between gun and bullet but cannot change the total, which is zero before and after.
- **trap**: Equating the kinetic energies of gun and bullet. Only the momenta are equal and opposite.
- **ncert**: NCERT Physics XI, 4.7 Conservation of Momentum

![figure](bakeoff/sonnet-05.webp)
- figure spec: `{"family": "collision", "before": [{"label": "M + m", "v": "0", "dir": "right", "size": 2}], "after": [{"label": "M", "v": "V", "dir": "left", "size": 2}, {"label": "m", "v": "v", "dir": "right", "size": 1}], "stuck": false}`
- **script problems**: gist 179 chars

## 6. (4.8) Equilibrium of a particle under three concurrent forces

### claude-haiku-5-5
**Equilibrium: three concurrent forces sum to zero**: A particle is in equilibrium when the vector sum of all forces on it is zero; the third force balances the resultant of the other two.

A particle is in equilibrium when the net force on it is zero. For three concurrent forces, the vector sum of the three must vanish. The third force therefore equals the negative of the resultant of the first two. Its magnitude matches the resultant, and it points exactly opposite to it. Equilibrium means the particle is at rest or moving at constant velocity, which is the same condition from the first law. To find the balancing force, add the first two forces by components, then reverse the result. Keep signs consistent along each axis.

- **formula**: \vec F_1+\vec F_2+\vec F_3=0
- **example**: F₁ = 30 N east, F₂ = 40 N north. Resultant of F₁ and F₂ is (30, 40) N, magnitude 50 N. The balancing force F₃ = (−30, −40) N, magnitude 50 N, directed 53.13° south of west.
- **shortcut**: For three forces in equilibrium, Lami's theorem gives F₁/sinα₁ = F₂/sinα₂ = F₃/sinα₃, where α is the angle between the other two forces.
- **insight**: A picture hung by two wires is held only when the wire pulls balance the weight. Any imbalance would make it swing.
- **trap**: Adding the magnitudes of the forces instead of adding their components as vectors.
- **ncert**: NCERT Physics XI, 4.8 Equilibrium of a Particle

![figure](bakeoff/haiku-06.webp)
- figure spec: `{"family": "vectors", "vectors": [{"deg": 0, "len": 0.6, "label": "F₁", "components": false, "angle_label": ""}, {"deg": 90, "len": 0.8, "label": "F₂", "components": false, "angle_label": ""}, {"deg": 233.13, "len": 1.0, "label": "F₃", "components": false, "angle_label": ""}], "resultant": null}`

### gemini-3-flash-preview
**Equilibrium of a Particle**: A particle is in equilibrium if the vector sum of all forces on it is zero.

Equilibrium occurs when a particle experiences zero net force, resulting in zero acceleration. For concurrent forces (forces acting at a single point), equilibrium requires their vector sum to vanish. If three forces F1, F2, and F3 are in equilibrium, the resultant of F1 and F2 must be equal and opposite to F3. This is often solved by splitting forces into perpendicular components (ΣFx=0, ΣFy=0) or using Lami’s Theorem for three forces.

- **formula**: \sum \vec{F}_i = 0
- **example**: A 6 kg mass is suspended by a string. A horizontal force F pulls it until the string makes 37° with the vertical. Tension T cos 37° = 60 N and T sin 37° = F. T = 60/0.8 = 75 N. Thus, F = 75 × 0.6 = 45 N.
- **shortcut**: Lami's Theorem: F1/sinα = F2/sinβ = F3/sinγ where α, β, γ are angles opposite to F1, F2, F3.
- **insight**: Equilibrium doesn't mean the object is 'stopped'; it can be moving at a perfectly steady speed in a straight line.
- **trap**: Missing the force of gravity (weight) when drawing the free-body diagram.
- **ncert**: NCERT Physics XI, 4.8 Equilibrium of a Particle

![figure](bakeoff/gemini-06.webp)
- figure spec: `{"family": "mechanics", "ceiling": true, "bodies": [{"id": "M", "shape": "ball", "label": "m", "on": "hang", "x": 0.6, "y": 0.4, "angle": 30, "length": 0.5}], "forces": [{"on": "M", "dir": "string", "label": "T", "kind": "force"}, {"on": "M", "dir": "down", "label": "mg", "kind": "force"}, {"on": "M", "dir": "right", "label": "F", "kind": "force"}]}`

### claude-sonnet-5-5
**Three concurrent forces in equilibrium add to zero**: A particle under three concurrent forces is in equilibrium if their vector sum is zero. Then any one force is equal and opposite to the resultant of the other two.

A particle is in equilibrium when the net force on it is zero, which means a = 0, so it is at rest or moving uniformly. For three concurrent forces the vectors form a closed triangle. Resolve into components: the sum of x-components is zero and the sum of y-components is zero. Equivalent is Lami's theorem: each force is proportional to the sine of the angle between the other two. A common case is a weight hung from two strings. Each tension is found by applying the two component equations, with the vertical components together balancing the weight.

- **formula**: \vec T_1+\vec T_2+\vec W=0
- **example**: A 5 kg lamp (W = 50 N, g = 10 m/s²) hangs from two strings at 30° and 60° to the horizontal, perpendicular to each other. T₁ = 50 sin30° = 25 N and T₂ = 50 cos30° = 43.3 N. Check: T₁cos30° = T₂cos60° = 21.65 N horizontally.
- **shortcut**: With perpendicular strings, each tension is W times the sine or cosine of the angle. The steeper string carries the larger tension.
- **insight**: Horizontal components must cancel each other, and the vertical components together must carry the weight.
- **trap**: Assuming equal tensions in both strings, which is true only when the angles are symmetric.
- **ncert**: NCERT Physics XI, 4.8 Equilibrium of a Particle

![figure](bakeoff/sonnet-06.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "none"}, "ceiling": true, "bodies": [{"id": "A", "shape": "ball", "label": "W", "on": "free", "x": 0.5, "y": 0.45}], "forces": [{"on": "A", "dir": 150, "label": "T₁", "kind": "force", "len": 1.2, "at": "centre"}, {"on": "A", "dir": 60, "label": "T₂", "kind": "force", "len": 1.4, "at": "centre"}, {"on": "A", "dir": "down", "label": "mg", "kind": "force", "len": 1.2, "at": "centre"}], "notes": [{"x": 0.5, "y": 0.95, "text": "T₁ + T₂ + mg = 0"}]}`
- **script problems**: gist 163 chars

## 7. (4.9) Static, limiting and kinetic friction

### claude-haiku-5-5
**Static, limiting and kinetic friction: how they compare**: Static friction adjusts up to μₛN; once sliding starts, friction falls to a constant μₖN, which is usually smaller than the limiting value.

Friction is a contact force parallel to the surfaces, opposing the motion or the tendency to move. While the body is at rest, static friction matches whatever applied force is present, up to a maximum f_s,max = μₛN. The limiting value is reached just before slipping. After sliding begins, kinetic friction takes over with a roughly constant value f_k = μₖN, which is smaller than the limiting value, so it is easier to keep a body moving than to start it. Here N is the normal reaction, and μₛ is greater than or equal to μₖ. The friction force does not depend on the area of contact in the standard model.

- **formula**: f_s\le\mu_s N,\quad f_k=\mu_k N
- **example**: A 10 kg block on a floor with μₛ = 0.4, μₖ = 0.3, g = 9.8 m/s². N = 98 N, f_s,max = 39.2 N, f_k = 29.4 N. Applied 20 N: block stays at rest, f = 20 N. Applied 50 N: it slides, a = (50 − 29.4)/10 = 2.06 m/s².
- **shortcut**: Static friction is whatever is needed to prevent sliding, up to μₛN. Once the block moves, use μₖN. Always check whether the block moves first.
- **insight**: Starting a heavy trunk takes more push than keeping it sliding. The grip just before slipping is stronger than the grip while sliding.
- **trap**: Using μₛN as the friction force when the block is already sliding. Once it slides, use μₖN.
- **ncert**: NCERT Physics XI, 4.9 Friction (Common Forces)

![figure](bakeoff/haiku-07.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "floor", "angle": 0, "rises": "right"}, "ceiling": false, "wall": false, "pulleys": [], "bodies": [{"id": "A", "shape": "block", "label": "m", "on": "surface", "t": 0.5}], "strings": [], "springs": [], "forces": [{"on": "A", "dir": "right", "label": "F", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "left", "label": "f", "kind": "force", "len": 0.8, "at": "contact"}, {"on": "A", "dir": "normal", "label": "N", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "down", "label": "mg", "kind": "force", "len": 1.0, "at": "`

### gemini-3-flash-preview
**Static, Limiting and Kinetic Friction**: Friction opposes relative motion; it's static until a limit, then becomes kinetic.

Friction is a contact force parallel to the surface. Static friction (fs) is self-adjusting; it exactly matches the applied force to prevent sliding. Its maximum value is Limiting Friction (fs_max = μsN). Once the applied force exceeds this, the object slides, and Kinetic Friction (fk = μkN) takes over. Generally, μk is slightly less than μs because it's harder to start motion than to keep it going. Friction depends on the normal force (N) and surface materials, but is independent of the contact area.

- **formula**: f_s \leq \mu_s N, \quad f_k = \mu_k N
- **example**: A 5 kg block (μs=0.5, μk=0.4) is on a floor (N=49N). Limiting friction is 0.5 × 49 = 24.5 N. If you push with 20 N, the block doesn't move and friction is 20 N. If you push with 30 N, it slides and friction becomes 0.4 × 49 = 19.6 N.
- **shortcut**: Static friction is always 'just enough' to stop motion, up to its limit μsN.
- **insight**: On a microscopic level, friction is the 'interlocking' of tiny jagged peaks and valleys on seemingly smooth surfaces.
- **trap**: Assuming static friction is always μsN. It only reaches μsN at the verge of sliding.
- **ncert**: NCERT Physics XI, 4.9 Friction
- figure spec: `{"family": "graph", "x": {"label": "Applied Force (F)", "min": 0, "max": 10}, "y": {"label": "Friction (f)", "min": 0, "max": 10}, "curves": [{"fn": "x*(x<7) + 5*(x>=7)", "label": "f vs F"}], "points": [{"x": 7, "y": 7, "label": "Limiting"}], "notes": [{"x": 0.3, "y": 0.4, "text": "Static (f=F)"}, {"x": 0.8, "y": 0.5, "text": "Kinetic"}]}`
- **script problems**: figure: bad curve 'x*(x<7) + 5*(x>=7)': bad function: x*(x<7) + 5*(x>=7)

### claude-sonnet-5-5
**Friction is static up to a limit, then kinetic**: Static friction matches the applied force up to a maximum μ_s N. Once sliding starts, kinetic friction is a constant μ_k N, which is smaller.

Friction acts along the contact surface and opposes relative motion or its tendency. While the body is at rest, static friction equals the applied force and has any value up to the limit f_max = μ_s N. At this limit, friction is called limiting friction. Once the body slides, kinetic friction acts, f_k = μ_k N, and it is usually less than the limiting value, so μ_k < μ_s. Both coefficients depend on the pair of surfaces and are pure numbers. To a good approximation, friction does not depend on the contact area. N is the normal force, which is not always mg.

- **formula**: f_s\le\mu_s N,\; f_k=\mu_k N
- **example**: A 10 kg block on a floor has μ_s = 0.5 and μ_k = 0.4 (g = 10 m/s²). N = 100 N, so f_max = 50 N. A 30 N push: block stays, f = 30 N. A 60 N push: it slides, f = 0.4 × 100 = 40 N, a = (60 − 40)/10 = 2 m/s².
- **shortcut**: Compare the applied force with μ_s N first. If it is smaller, f = applied force. If it is larger, use μ_k N and F = ma.
- **insight**: Pushing a heavy almirah is hardest at the start. Once it moves, you need less force because μ_k < μ_s.
- **trap**: Using f = μ_s N whenever the body is at rest. Static friction is only equal to μ_s N at the point of slipping.
- **ncert**: NCERT Physics XI, 4.9 Common Forces in Mechanics

![figure](bakeoff/sonnet-07.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "shape": "block", "label": "m", "on": "surface", "t": 0.5}], "forces": [{"on": "A", "dir": "right", "label": "F", "kind": "force", "len": 1.3, "at": "centre"}, {"on": "A", "dir": "left", "label": "f", "kind": "force", "len": 0.9, "at": "contact"}, {"on": "A", "dir": "normal", "label": "N", "kind": "force", "at": "contact"}, {"on": "A", "dir": "down", "label": "mg", "kind": "force", "at": "centre"}], "notes": [{"x": 0.5, "y": 0.9, "text": "f ≤ μs N (static), f = μk N (sliding)"}]}`

## 8. (4.9) Block on a rough incline and the angle of repose

### claude-haiku-5-5
**Block on incline: angle of repose where tanθ = μₛ**: A block on a rough incline stays at rest while the angle is at most the angle of repose; at that angle tanθ equals μₛ.

A block on an incline has three forces: weight, normal reaction, and friction. Resolve weight into mg sinθ along the slope and mg cosθ perpendicular to it. The normal reaction is N = mg cosθ. Friction acts up the slope to resist the tendency to slide down. The block stays at rest while mg sinθ ≤ μₛ mg cosθ, which means tanθ ≤ μₛ. The largest angle for which the block stays at rest is called the angle of repose, θ_r. At that limit, tanθ_r = μₛ. This value depends only on the surfaces in contact, not on the mass of the block.

- **formula**: \tan\theta_r=\mu_s
- **example**: A 5 kg block on an incline with μₛ = 0.5 and g = 9.8 m/s². θ_r = tan⁻¹(0.5) ≈ 26.6°. Check at this angle: mg sinθ ≈ 49 × 0.447 ≈ 21.9 N, and μₛN = 0.5 × 49 × 0.894 ≈ 21.9 N. The two are equal.
- **shortcut**: Angle of repose: tanθ_r = μₛ. Block slides if tanθ > μₛ. The mass of the block does not change the answer.
- **insight**: A heap of sand stands at a fixed slope. The slope angle settles where the friction between grains just holds the pile.
- **trap**: Putting friction down the slope when the block is at rest. Static friction at rest acts up the slope.
- **ncert**: NCERT Physics XI, 4.9 Friction (Common Forces)

![figure](bakeoff/haiku-08.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "incline", "angle": 30, "rises": "right"}, "ceiling": false, "wall": false, "pulleys": [], "bodies": [{"id": "A", "shape": "block", "label": "m", "on": "surface", "t": 0.5}], "strings": [], "springs": [], "forces": [{"on": "A", "dir": "normal", "label": "N", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "down", "label": "mg", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "up_slope", "label": "f", "kind": "force", "len": 0.8, "at": "contact"}], "notes": [{"x": 0.5, "y": 0.08, "text": "at rest if tanθ ≤ μₛ"}]}`

### gemini-3-flash-preview
**Angle of Repose**: The maximum angle of an incline at which a block remains stationary.

Place a block on an incline and slowly increase the tilt angle θ. Gravity has a component down the slope (mg sin θ) and a normal component (mg cos θ). Static friction fs opposes the downward pull. At a specific angle α, called the angle of repose, the block is on the verge of sliding. At this point, mg sin α = fs_max = μs (mg cos α). This simplifies to tan α = μs. This angle provides a direct way to measure the coefficient of static friction between two surfaces.

- **formula**: \tan \alpha = \mu_s
- **example**: A block just starts to slide down a wooden plank when the plank is raised to an angle of 30°. The coefficient of static friction between the block and the plank is μs = tan 30° = 1/√3 ≈ 0.577.
- **shortcut**: Angle of repose = Angle of friction. If θ < α, the block stays put.
- **insight**: The mass of the block doesn't matter! A heavy crate and a small stone of the same material will slide at the same angle.
- **trap**: Using sin instead of cos for the normal force. Remember: N = mg cos θ on an incline.
- **ncert**: NCERT Physics XI, 4.9 Friction

![figure](bakeoff/gemini-08.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "incline", "angle": 30, "rises": "right"}, "bodies": [{"id": "C", "shape": "block", "label": "m", "on": "surface", "t": 0.5}], "forces": [{"on": "C", "dir": "down_slope", "label": "mg sin θ", "kind": "force"}, {"on": "C", "dir": "up_slope", "label": "f", "kind": "force"}, {"on": "C", "dir": "normal", "label": "N", "kind": "force"}, {"on": "C", "dir": "down", "label": "mg", "kind": "force"}]}`

### claude-sonnet-5-5
**Block on a rough incline: angle of repose tanθ = μ_s**: A block just begins to slip when the incline angle equals the angle of repose, where tanθ = μ_s. It does not depend on the block's mass.

On an incline of angle θ, the weight splits into mg sinθ along the slope and mg cosθ perpendicular to it. So N = mg cosθ, and the maximum static friction is μ_s mg cosθ. The block stays at rest while mg sinθ ≤ μ_s mg cosθ, that is tanθ ≤ μ_s. The angle at which sliding is about to begin is the angle of repose, tanθ = μ_s. Beyond it, the block slides down with a = g(sinθ − μ_k cosθ). The mass cancels in both results.

- **formula**: \tan\theta=\mu_s
- **example**: For μ_s = 0.5, the angle of repose is tan⁻¹(0.5) ≈ 26.6°. On a 30° incline the block slides. With μ_k = 0.3 and g = 10 m/s², a = 10(sin30° − 0.3 cos30°) = 10(0.5 − 0.26) ≈ 2.4 m/s² down the slope.
- **shortcut**: Slips when tanθ > μ_s. While at rest on a slope, friction is mg sinθ, not μ_s mg cosθ.
- **insight**: Dry sand heaps up to a fixed slope angle. Beyond that angle it slides, which is the angle of repose of the material.
- **trap**: Writing N = mg on an incline. The normal force is mg cosθ.
- **ncert**: NCERT Physics XI, 4.9 Common Forces in Mechanics

![figure](bakeoff/sonnet-08.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "incline", "angle": 30, "rises": "right"}, "bodies": [{"id": "A", "shape": "block", "label": "m", "on": "surface", "t": 0.5}], "forces": [{"on": "A", "dir": "down", "label": "mg", "kind": "force", "at": "centre"}, {"on": "A", "dir": "normal", "label": "N", "kind": "force", "at": "contact"}, {"on": "A", "dir": "up_slope", "label": "f", "kind": "force", "len": 0.9, "at": "contact"}], "notes": [{"x": 0.2, "y": 0.9, "text": "θ"}]}`

## 9. (4.10) Maximum safe speed on a banked road with friction

### claude-haiku-5-5
**Banked road: maximum safe speed with friction**: On a banked curve, friction acts down the slope at the limit, giving the highest safe speed from v² = rg(tanθ + μ)/(1 − μ tanθ).

On a banked curve, the normal reaction supplies a horizontal component toward the centre, and friction supplements it. For the highest safe speed, friction acts down the slope, opposing the tendency to skid outward. Resolve forces vertically and horizontally. Vertically, N cosθ = mg + f sinθ. Horizontally, N sinθ + f cosθ = mv²/r with f = μN. Dividing and simplifying gives v²_max = rg(tanθ + μ)/(1 − μ tanθ). A speed above this value makes the car skid up the bank. A speed below it makes friction act up the slope.

- **formula**: v^2=rg\frac{\tan\theta+\mu}{1-\mu\tan\theta}
- **example**: A curve with r = 50 m, banking angle θ = 15°, μ = 0.3, g = 9.8 m/s². tan15° = 0.268. Numerator: 0.268 + 0.3 = 0.568. Denominator: 1 − 0.3 × 0.268 = 0.920. v² = 490 × 0.568/0.920 ≈ 302.6, so v_max ≈ 17.4 m/s (about 63 km/h).
- **shortcut**: Use tanθ form. For a frictionless bank, v² = rg tanθ. Friction adds to both terms in the numerator and denominator.
- **insight**: Highway curves are banked so cars can take turns without relying on friction alone, which is why slow speeds are safer on sharp bends.
- **trap**: Putting friction up the slope in the maximum-speed case. At the maximum speed, friction points down the slope.
- **ncert**: NCERT Physics XI, 4.10 Circular Motion

![figure](bakeoff/haiku-09.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "incline", "angle": 15, "rises": "right"}, "ceiling": false, "wall": false, "pulleys": [], "bodies": [{"id": "A", "shape": "car", "label": "m", "on": "surface", "t": 0.5}], "strings": [], "springs": [], "forces": [{"on": "A", "dir": "normal", "label": "N", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "down", "label": "mg", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "down_slope", "label": "f", "kind": "force", "len": 0.7, "at": "contact"}], "notes": []}`

### gemini-3-flash-preview
**Circular Motion on a Banked Road**: Raising the outer edge of a curve allows for safer turns at higher speeds.

On a flat road, only friction provides the centripetal force needed for a turn. On a banked road (angled at θ), the normal force N also contributes a horizontal component (N sin θ) toward the center. This reduces reliance on friction. For a given radius R and banking angle θ, there is an 'optimum speed' where zero friction is needed. The maximum safe speed vmax occurs when friction acts down the slope to prevent outward skidding.

- **formula**: v_{max} = \sqrt{Rg \frac{\mu_s + \tan \theta}{1 - \mu_s \tan \theta}}
- **example**: A track of radius 100 m is banked at 45°. If μs = 0.5, then vmax = √[100 × 9.8 × (0.5 + 1) / (1 - 0.5 × 1)] = √[980 × 1.5 / 0.5] = √2940 ≈ 54.2 m/s.
- **shortcut**: Optimum speed (no friction): v = √(Rg tan θ).
- **insight**: Banking 'aims' the road's support force toward the center of the circle, helping the car turn naturally.
- **trap**: Thinking banking is only for high speeds. It also prevents slipping inward at very low speeds if the road is icy.
- **ncert**: NCERT Physics XI, 4.10 Circular Motion

![figure](bakeoff/gemini-09.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "incline", "angle": 20, "rises": "right"}, "bodies": [{"id": "D", "shape": "car", "label": "m", "on": "surface", "t": 0.5}], "forces": [{"on": "D", "dir": "normal", "label": "N", "kind": "force"}, {"on": "D", "dir": "down_slope", "label": "f", "kind": "force"}, {"on": "D", "dir": "down", "label": "mg", "kind": "force"}], "notes": [{"x": 0.1, "y": 0.5, "text": "Center of curve ←"}]}`

### claude-sonnet-5-5
**Maximum safe speed on a banked road with friction**: On a road banked at θ with friction coefficient μ, the maximum speed is v² = rg(μ + tanθ)/(1 − μ tanθ). It is independent of the car's mass.

A banked road lets the horizontal parts of N and friction supply the centripetal force. At the maximum speed, friction acts down the slope and is at its limit μN. Vertically, N cosθ = mg + μN sinθ. Horizontally, N sinθ + μN cosθ = mv²/r. Dividing gives the formula. For μ = 0 the speed becomes √(rg tanθ), the ideal banking speed, with no friction needed. The mass cancels, so heavy and light vehicles have the same limit. The minimum safe speed has the sign of μ reversed.

- **formula**: v^2=rg\frac{\mu+\tan\theta}{1-\mu\tan\theta}
- **example**: A bend has r = 90 m, tanθ = 1/3 (θ ≈ 18.4°), μ = 0.5, g = 10 m/s². (μ + tanθ) = 5/6 and (1 − μ tanθ) = 5/6, so the ratio is 1. v² = 90 × 10 = 900, so v_max = 30 m/s = 108 km/h.
- **shortcut**: Check the fraction first. If μ + tanθ equals 1 − μ tanθ, then v = √(rg). Without friction use v = √(rg tanθ).
- **insight**: Banking tilts N toward the centre, so part of the turning force comes free of friction. Friction then adds extra grip at higher speed.
- **trap**: Letting friction act up the slope at the maximum speed. It acts down the slope, toward the centre.
- **ncert**: NCERT Physics XI, 4.10 Circular Motion

![figure](bakeoff/sonnet-09.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "incline", "angle": 18, "rises": "right"}, "bodies": [{"id": "A", "shape": "car", "label": "m", "on": "surface", "t": 0.5}], "forces": [{"on": "A", "dir": "down", "label": "mg", "kind": "force", "at": "centre"}, {"on": "A", "dir": "normal", "label": "N", "kind": "force", "at": "contact"}, {"on": "A", "dir": "down_slope", "label": "f", "kind": "force", "len": 0.8, "at": "contact"}, {"on": "A", "dir": "left", "label": "v²/r", "kind": "accel", "len": 0.9, "at": "centre"}], "notes": [{"x": 0.2, "y": 0.9, "text": "θ"}, {"x": 0.2, "y": 0.15, "text": "centr`

## 10. (4.11) Two blocks connected by a string over a pulley (block on a table, one hanging)

### claude-haiku-5-5
**Block on table and hanging mass: common acceleration**: Both masses share one acceleration a = m₂g/(m₁ + m₂) and one string tension, found from the two separate equations of motion.

With an ideal string over a light, frictionless pulley, both bodies have the same acceleration magnitude. Write one equation for each body. For the hanging mass m₂, the weight minus the tension equals m₂a: m₂g − T = m₂a. For the block of mass m₁ on a frictionless table, the tension alone accelerates it: T = m₁a. Eliminate T by adding the two equations, which gives a = m₂g/(m₁ + m₂). The tension then follows from T = m₁a. This method works for any pair of masses connected by an ideal string.

- **formula**: a=\frac{m_2 g}{m_1+m_2},\quad T=m_1 a
- **example**: m₁ = 4 kg on a frictionless table, m₂ = 6 kg hanging, g = 9.8 m/s². a = 6 × 9.8/(4 + 6) = 5.88 m/s². T = m₁a = 4 × 5.88 = 23.5 N. Check: m₂g − T = 58.8 − 23.5 = 35.3 N = m₂a.
- **shortcut**: a = (driving weight)/(total mass). Tension equals m₁a, with the table mass alone. Verify using the hanging body's equation.
- **insight**: A hanging weight pulls the whole system like one body of total mass. The string carries force, not the weight's full value.
- **trap**: Assuming the tension equals m₂g. The tension equals m₂g only when the system does not accelerate.
- **ncert**: NCERT Physics XI, 4.11 Solving Problems in Mechanics

![figure](bakeoff/haiku-10.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "table", "angle": 0, "rises": "right"}, "ceiling": false, "wall": false, "pulleys": [{"id": "P"}], "bodies": [{"id": "A", "shape": "block", "label": "m₁", "on": "surface", "t": 0.5}, {"id": "B", "shape": "block", "label": "m₂", "on": "hang", "pulley": "P"}], "strings": [{"from": "A", "over": "P"}], "springs": [], "forces": [{"on": "A", "dir": "normal", "label": "N", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "down", "label": "m₁g", "kind": "force", "len": 1.0, "at": "centre"}, {"on": "A", "dir": "string", "label": "T", "kind": "`

### gemini-3-flash-preview
**Blocks Connected by a Pulley**: Solving motion for two masses connected by a string over a pulley.

Consider block m1 on a horizontal table connected by a string over a pulley to a hanging mass m2. Since the string is inextensible, both blocks have the same magnitude of acceleration 'a'. We write F=ma for each: For m1, Tension T - friction f = m1a. For m2, weight m2g - T = m2a. Adding these equations eliminates Tension to find 'a'. The tension T is then found by substituting 'a' back. This approach treats the system as a whole while respecting internal forces.

- **formula**: a = \frac{m_2 g - f}{m_1 + m_2}
- **example**: Mass m1=3kg (on smooth table), m2=2kg (hanging). Total mass = 5kg. Net pulling force = m2g = 19.6N. Acceleration a = 19.6/5 = 3.92 m/s². Tension T = m2(g-a) = 2(9.8 - 3.92) = 11.76 N.
- **shortcut**: Acceleration = (Net Pulling Force) / (Total Mass).
- **insight**: The string acts as a mediator, 'transferring' the weight of the hanging mass to the block on the table.
- **trap**: Forgetting m1 in the denominator for acceleration. Both masses are being accelerated by the force.
- **ncert**: NCERT Physics XI, 4.11 Solving Problems in Mechanics

![figure](bakeoff/gemini-10.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "table"}, "pulleys": [{"id": "P"}], "bodies": [{"id": "A", "shape": "block", "label": "m1", "on": "surface", "t": 0.4, "pulley": "P"}, {"id": "B", "shape": "block", "label": "m2", "on": "hang", "pulley": "P"}], "strings": [{"from": "A", "over": "P"}], "forces": [{"on": "B", "dir": "down", "label": "m2g", "kind": "force"}, {"on": "A", "dir": "right", "label": "T", "kind": "force"}, {"on": "A", "dir": "left", "label": "f", "kind": "force"}]}`

### claude-sonnet-5-5
**Block on a table tied over a pulley to a hanging block**: For a smooth table, a = m₂g/(m₁ + m₂) and T = m₁m₂g/(m₁ + m₂), with the same tension throughout the string. T is always less than m₂g.

Block m₁ lies on a smooth table, tied by a light string over a frictionless pulley to a block m₂ hanging at the edge. Draw a free-body diagram for each block. The string is light and inextensible, so tension T and acceleration a are the same for both. For m₁ along the table: T = m₁a. For m₂ vertically: m₂g − T = m₂a. Adding, a = m₂g/(m₁ + m₂), and T = m₁m₂g/(m₁ + m₂). With table friction μ, the first equation is T − μm₁g = m₁a. The vertical forces on m₁ cancel (N = m₁g), so they do not affect the motion.

- **formula**: a=\frac{m_2 g}{m_1+m_2}
- **example**: m₁ = 3 kg on a smooth table, m₂ = 2 kg hanging, g = 10 m/s². a = 2 × 10/(3 + 2) = 4 m/s². T = m₁a = 3 × 4 = 12 N. Check on m₂: 20 − 12 = 8 N = 2 × 4 N.
- **shortcut**: a = (net pulling weight)/(total mass), because the whole system moves together. Then T = m₁a for the block on the table.
- **insight**: Only m₂g drives the motion, but it must accelerate both masses, so a is less than g and T is less than m₂g.
- **trap**: Taking T = m₂g. That holds only when m₂ is at rest or moves with constant velocity.
- **ncert**: NCERT Physics XI, 4.11 Solving Problems in Mechanics

![figure](bakeoff/sonnet-10.webp)
- figure spec: `{"family": "mechanics", "surface": {"type": "table"}, "pulleys": [{"id": "P"}], "bodies": [{"id": "A", "shape": "block", "label": "m₁", "on": "surface", "t": 0.4}, {"id": "B", "shape": "block", "label": "m₂", "on": "hang", "pulley": "P"}], "strings": [{"from": "A", "over": "P"}], "forces": [{"on": "A", "dir": "string", "label": "T", "kind": "force", "len": 1.0, "at": "contact"}, {"on": "A", "dir": "normal", "label": "N", "kind": "force", "at": "contact"}, {"on": "A", "dir": "down", "label": "m₁g", "kind": "force", "at": "centre"}, {"on": "B", "dir": "string", "label": "T", "kind": "force", "le`
