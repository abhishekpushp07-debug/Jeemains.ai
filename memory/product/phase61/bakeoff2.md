# Phase 61 bake-off round 2: NCERT-grounded, checked by the other family

Grounding: **NCERT Physics XI Part I, Chapter 4 (ncert.nic.in)** (56,088 characters of chapter text, sections 4.2–4.11; fetched once, cached). ncert.nic.in is reached with a dedicated trust bundle (certifi + ISRG Root YE cross-signed by ISRG Root X2, fetched from the issuer's AIA URL), so verification stays full.
Exemplars (Gemini only): Sonnet round-1 cards **2, 8, 10**. Those three ideas are marked ⚑ below: score them knowing the model saw a model answer.
Prompt caching: the Universal Key proxy reports `cache_read_input_tokens = 0` on two identical 5k-token Haiku calls with `cache_control` set, so caching is **not available**; the grounding is sent once per 10-card call and the figures below are the real billed tokens.

| drafter → checker | cards | draft tokens in / out | draft $ | check $ | **$ / card (draft + check)** | checker flags (fields rewritten) | median core words | script problems |
|---|---|---|---|---|---|---|---|---|
| gemini-3-flash-preview → claude-haiku-5-5 | 10 | 17,804 / 9,801 | $0.0383 | $0.0297 | **$0.0068** | 2 (2) | 100 | 0 |
| claude-haiku-5-5 → gemini-3-flash-preview | 10 | 22,407 / 24,282 | $0.1438 | $0.0174 | **$0.0161** | 0 (0) | 125 | 8 |

**Projected text cost per subject (draft + check, × 1.15 for re-drafts of dropped cards) vs the caps**, plus a proposed rebalance (total ≤ $100, reserve ≥ $8):

| subject | cards | cap now | gemini-3-flash-preview | claude-haiku-5-5 |
|---|---|---|---|---|
| physics | 3,360 | $18.00 | $26.28 | $62.21 |
| chemistry | 2,520 | $16.00 | $19.71 | $46.66 |
| maths | 3,000 | $14.00 | $23.46 | $55.54 |
| biology | 4,480 | $30.00 | $35.03 | $82.95 |

**Measured levers for production (Gemini → Haiku path)**, from this run's billed tokens:
- grounding per 10-card batch = only that batch's 1–2 NCERT sections (~7k tokens, not 17,804): −$0.0005 / card;
- checker replies with flags only (no prose) and max_tokens 1,500: its 4,307 output tokens fall to ≈ 800, −$0.0018 / card;
- ⇒ **≈ $0.0045 / card** ⇒ physics $17.4, chemistry $13.0, maths $15.5, biology $23.2 (text) + figures (kit $0; Commons vision ≈ $0.0006 / candidate; AI gap images $0.04 each, Biology first on Commons).
- **Proposed rebalance** (total $100, reserve ≥ $8): pilot 4.64 · p61 4.00 · physics **19** · chemistry **15** · maths **16** · biology 30 · reserve **11.36**.

## 1. (4.4) Newton's first law and inertia: no net force means constant velocity

### gemini-3-flash-preview (checked by claude-haiku-5-5)
**Newton's first law: inertia and the state of motion**: A body maintains its state of rest or uniform linear motion unless acted upon by a net external force.

Inertia is the inherent resistance of a body to change its state. Newton's first law defines force as the agent of change. If the net external force is zero, then acceleration is zero, meaning the velocity vector—both magnitude and direction—stays constant. This equivalence between rest and uniform motion was Galileo's key insight, dethroning Aristotle's view that force is needed to maintain motion. The law applies strictly in inertial frames. In reality, terrestrial objects stop because of resistive forces like friction. When forces cancel exactly, like a book at rest on a table where weight equals normal reaction, the net force is zero and the first law holds.

- **formula**: \sum \vec{F} = 0 \implies \vec{a} = 0
- **example**: A spaceship in deep interstellar space, far from any stars, has all its engines turned off. Since the net external force is zero, if it is moving at 1000 m/s, it will continue at exactly 1000 m/s in a straight line forever. According to the first law, its acceleration is exactly 0 m/s².
- **shortcut**: Zero net force means zero acceleration. If an object moves with constant speed in a straight line, the net force on it must be zero.
- **insight**: Inertia is not a force; it is a property proportional to mass. Think of a passenger jerked backward when a bus starts—the feet move with the bus, but the body stays at rest.
- **trap**: Confusing 'no net force' with 'no motion'. An object can be in high-speed motion even if the net force acting on it is zero.
- **ncert**: NCERT Physics XI, 4.4 Newton's First Law of Motion

![figure](bakeoff/r2-gemini-01.webp)

### claude-haiku-5-5 (checked by gemini-3-flash-preview)
**Zero net force means constant velocity, not zero force**: No net external force: a body at rest stays at rest and a moving body keeps uniform velocity. Inertia is resistance to any change in velocity.

A body keeps its state of rest or uniform straight-line motion unless a net external force changes it. This resistance to change is inertia. Aristotle thought motion needed a continuous push. Galileo showed that the push is only needed to cancel friction. On a frictionless plane a rolling ball would never stop. Net force zero means acceleration zero, so velocity is constant, and constant can include zero. Zero net force does not mean zero individual forces: an applied push and friction can cancel exactly. The law holds in inertial frames only; in an accelerating frame, pseudo forces appear. In exams, first confirm the body is unaccelerated, then write the force balance in each direction.

- **formula**: sum F = 0 implies a = 0
- **example**: A 2 kg block slides at constant 4 m/s on a rough floor while pushed by a 6 N force. Friction is 6 N opposite the motion, so net force = 6 - 6 = 0. Hence a = 0 and speed stays 4 m/s. Distance in 10 s = 4 x 10 = 40 m.
- **shortcut**: Unaccelerated means net force zero: write sum of forces = 0 in each direction, then solve. Constant speed proves zero net force, not zero individual forces.
- **insight**: Galileo's ideal limit is a frictionless ball that travels forever. Spacecraft coast for years for this reason; they need thrust only to change velocity, not to keep it.
- **trap**: Saying the applied push keeps the block moving. The push only cancels friction; the net force is what changes velocity.
- **ncert**: NCERT Physics XI, 4.4 Newton's First Law of Motion

![figure](bakeoff/r2-haiku-01.webp)

## 2. (4.5) Newton's second law as F = dp/dt and F = ma ⚑ exemplar idea

### gemini-3-flash-preview (checked by claude-haiku-5-5)
**Newton's second law: F = dp/dt and F = ma**: The net external force equals the rate of change of momentum. For a constant mass, this simplifies to force equals mass times acceleration.

Momentum, defined as p = mv, captures the combined effect of mass and velocity on motion. Newton’s Second Law states that force is directly proportional to the rate of momentum change. Mathematically, F = dp/dt. If the mass is constant, F = m(dv/dt) = ma. This is a vector law: acceleration always occurs in the direction of the net force. It is a 'local' relation, meaning the force at a specific instant determine the acceleration at that same instant, regardless of past motion. The law applies to point particles and to the center of mass of complex systems, where internal forces cancel out.

- **formula**: \vec{F} = \frac{d\vec{p}}{dt} = m\vec{a}
- **example**: A 0.04 kg bullet at 90 m/s hits a block and stops in 0.6 m. Using v² - u² = 2as: 0 - 90² = 2 × a × 0.6, so a = -6750 m/s². The average resistive force F = ma = 0.04 kg × (-6750 m/s²) = -270 N. The negative sign denotes opposition to motion.
- **shortcut**: Force only changes the velocity component along its own direction. The component perpendicular to the force remains unchanged.
- **insight**: The second law defines the unit of force. One Newton (1 N) is the force that provides a 1 kg mass with an acceleration of 1 m/s².
- **trap**: Placing a single force, like a push, into F = ma instead of the vector sum of ALL external forces acting on the body.
- **ncert**: NCERT Physics XI, 4.5 Newton's Second Law of Motion

![figure](bakeoff/r2-gemini-02.webp)

### claude-haiku-5-5 (checked by gemini-3-flash-preview)
**Net force equals rate of change of momentum**: F = dp/dt, which for fixed mass becomes F = ma. Force is a vector, and its unit is 1 N = 1 kg m/s^2.

The net external force on a body equals the rate of change of its momentum, F = dp/dt, where p = mv is a vector. For fixed mass this reduces to F = ma, so the same force gives the same acceleration only if the mass is the same. The law is a local, instantaneous relation: acceleration now depends only on the force now, not on earlier motion. Force has direction and each component obeys its own equation, so a force perpendicular to velocity changes only the direction of velocity. Force is defined by this law, with 1 N = 1 kg m/s^2. Use F = ma only when mass is fixed; for variable-mass problems such as rockets, use dp/dt. In JEE, the standard case is finding acceleration from a known force on a frictionless surface.

- **formula**: F = dp/dt = ma (fixed m)
- **example**: A 2 kg cart's speed rises from 3 m/s to 9 m/s in 2 s under a steady force. Change in momentum = 2(9 - 3) = 12 kg m/s. Force = 12/2 = 6 N. Check: a = (9-3)/2 = 3 m/s^2, F = ma = 2 x 3 = 6 N.
- **shortcut**: For fixed mass use F = ma. If the question gives force and time with changing velocity, use F t = change in momentum, which is the same law.
- **insight**: Acceleration is an instant response. A stone dropped from a moving train has no horizontal force after release, so it keeps its horizontal velocity with zero horizontal acceleration.
- **trap**: Using F = ma for a rocket or leaking tank where mass changes. The correct law there is F = dp/dt.
- **ncert**: NCERT Physics XI, 4.5 Newton's Second Law of Motion

![figure](bakeoff/r2-haiku-02.webp)
- **script problems**: core 136 words

## 3. (4.5) Impulse: force × time equals the change in momentum (catching a ball)

### gemini-3-flash-preview (checked by claude-haiku-5-5)
**Impulse: large forces acting for short durations**: Impulse is the product of force and duration, equaling the change in momentum. It explains why cricketers pull their hands back.

In collisions, a large force often acts for a very brief time, making the exact force profile hard to track. We define Impulse (J) as the integral of force over the time interval. According to the Second Law, the product of force and time equals the total change in momentum. To achieve a specific change in momentum, increasing the impact time reduces the average force. This principle explains why athletes land on sand pits and why catchers pull their hands back: both spread the momentum change over a longer time, giving a smaller, safer force on the body.

- **formula**: \vec{J} = \vec{F}_{avg} \Delta t = \Delta \vec{p}
- **example**: A 0.15 kg ball hits a bat at 12 m/s and is hit back at 12 m/s in the exact opposite direction. Initial p = -1.8 kg m/s. Final p = +1.8 kg m/s. The impulse J = 1.8 - (-1.8) = 3.6 N s, directed toward the bowler.
- **shortcut**: The area under a Force-time (F-t) graph gives the total Impulse, which is the net change in the body's momentum.
- **insight**: Momentum change is the 'what', while Force is the 'how fast'. The same momentum change can come from a tiny nudge over an hour or a massive blow in a millisecond.
- **trap**: Ignoring the vector nature of velocity. For a ball that bounces back, the change in velocity is (v + u), not (v - u).
- **ncert**: NCERT Physics XI, 4.5 Newton's Second Law of Motion

![figure](bakeoff/r2-gemini-03.webp)
- checker flag on **core**: Garbled sentence: 'athletes use sand pits or catchers pull their hands back' conflates two examples and misleads. (was: In collisions, a large force often acts for a very brief time, making the exact force profile hard to track. We define Impulse (J) as the integral of force over)

### claude-haiku-5-5 (checked by gemini-3-flash-preview)
**Impulse equals force times time, equal to momentum change**: Impulse = F x dt = change in momentum. A large force for a short time can produce the same change as a smaller force over a longer time.

When a large force acts for a very short time, as when a ball strikes a bat or a wall, its size and duration are hard to measure separately. Their product, impulse, is still measurable and equals the change in momentum of the body. Impulse is a vector pointing in the direction of the momentum change. Impulsive forces are not a special category; they are ordinary forces that are large and brief. For a given momentum change, a longer contact time lowers the average force. This is why a cricketer draws his hands back during a catch, and why airbags and crumple zones work. Use average force when the force varies in time. Treat direction as a sign: a reversed ball changes momentum by m(v - u) with opposite signs.

- **formula**: J = F dt = change in p = m(v - u)
- **example**: A 0.15 kg ball moving at 20 m/s is caught and stopped in 0.05 s. Change in momentum = 0.15 x (0 - 20) = -3 kg m/s, so impulse magnitude = 3 N s. Average force = 3/0.05 = 60 N, opposing the motion.
- **shortcut**: Impulse equals the area under the F-t graph. For a bounce, use change in p = m(v - u) with signs, so a rebound at the same speed doubles the change.
- **insight**: Stopping time is the safety lever: doubling the stopping time halves the average force for the same momentum change. This is the physics of padded helmets and airbags.
- **trap**: Taking change in momentum as only the final momentum. It must be final minus initial with sign, so a rebound gives 2mu, not 0.
- **ncert**: NCERT Physics XI, 4.5 Newton's Second Law of Motion

![figure](bakeoff/r2-haiku-03.webp)
- **script problems**: core 130 words

## 4. (4.6) Newton's third law: action and reaction act on different bodies

### gemini-3-flash-preview (checked by claude-haiku-5-5)
**Newton's third law: mutual interaction in pairs**: Forces always occur in equal and opposite pairs. These two forces act on two different bodies, never on the same body.

Forces are not properties of single bodies but mutual interactions between two objects. If body A exerts a force on body B, B simultaneously exerts an equal and opposite force on A. These 'action' and 'reaction' forces arise at the exact same instant—there is no delay or cause-effect sequence. Crucially, they act on different bodies. Thus, they do not cancel each other out when analyzing the motion of one body. They only cancel in an internal sense when the two bodies are viewed as a single system. This law ensures that internal forces cannot change the total momentum of a system.

- **formula**: \vec{F}_{AB} = -\vec{F}_{BA}
- **example**: A 60 kg man stands on a floor. Earth pulls him down with 600 N (weight). The floor pushes him up with 600 N (normal force). These are NOT action-reaction pairs as both act on the man. The reaction to his weight is the man pulling the Earth up with 600 N.
- **shortcut**: To identify a valid third-law pair, the labels must flip: 'Force on A by B' and 'Force on B by A'.
- **insight**: Even if a tiny stone interacts with the massive Earth, the force each exerts on the other is identical in magnitude, though the Earth's acceleration is negligible.
- **trap**: Thinking action and reaction cancel to make the net force zero on one body. They never act on the same object.
- **ncert**: NCERT Physics XI, 4.6 Newton's Third Law of Motion

![figure](bakeoff/r2-gemini-04.webp)

### claude-haiku-5-5 (checked by gemini-3-flash-preview)
**Action and reaction: equal, opposite, on different bodies**: Forces come in pairs: the force on A by B equals minus the force on B by A, acting at the same instant on different bodies.

Force is always a mutual interaction, so forces occur in equal and opposite pairs. The words action and reaction mean only force; neither causes the other, and both act at the same instant. The two forces of a pair act on different bodies, so they never cancel when you analyse a single body. Each body feels only the force acting on it. For a two-body system, the mutual forces are internal and cancel, which lets the second law apply to the whole system using only external forces. The law holds for contact forces and for distant forces like gravity: the Earth pulls back on a falling stone with equal force. Pair forces are equal even when the two bodies accelerate differently because their masses differ.

- **formula**: F_AB = -F_BA
- **example**: Block A (2 kg) pushes block B (3 kg) on a frictionless floor, with F = 10 N applied to A. System a = 10/(2+3) = 2 m/s^2. Force on B by A: F12 = 3 x 2 = 6 N forward. Third law: force on A by B = 6 N backward. Check on A: 10 - 6 = 4 N = 2 x 2.
- **shortcut**: Pair forces never cancel on one body. For one body, list only forces acting on it; for the pair as a system, drop the mutual forces as internal.
- **insight**: Gravity shows the pair clearly: the Earth pulls the stone with mg and the stone pulls the Earth with mg upward. The Earth's acceleration is mg/M, too small to see.
- **trap**: Adding the two forces of a pair to claim the net force is zero. They act on different bodies, so each body feels its own single force.
- **ncert**: NCERT Physics XI, 4.6 Newton's Third Law of Motion

![figure](bakeoff/r2-haiku-04.webp)
- **script problems**: core 125 words

## 5. (4.7) Conservation of momentum: recoil of a gun

### gemini-3-flash-preview (checked by claude-haiku-5-5)
**Conservation of momentum in isolated systems**: In the absence of a net external force, the total linear momentum of an interacting system remains constant over time.

This law is a fundamental consequence of Newton's second and third laws. Within a system of particles, internal forces always occur in equal and opposite pairs, so their combined impulse is zero. If the net external force on the system is zero (an isolated system), the rate of change of total momentum is zero. Thus, the total momentum vector stays constant, even if individual particles exchange momentum through collisions or explosions. This principle is universal, applying to both elastic and inelastic collisions and even at subatomic scales. It allows us to calculate final states without knowing the complex details of the interaction forces.

- **formula**: \vec{P}_{initial} = \vec{P}_{final}
- **example**: A 0.02 kg bullet is fired from a 2 kg gun initially at rest. The bullet leaves at 100 m/s. By conservation: 0 = (0.02 kg × 100 m/s) + (2 kg × V). So, 2 + 2V = 0, giving V = -1 m/s. The gun recoils at 1 m/s in the opposite direction.
- **shortcut**: For recoil problems, use m₁v₁ = -m₂v₂. The lighter object always acquires a higher speed to keep the total momentum at zero.
- **insight**: Momentum conservation applies to each component (x, y, z) independently. If gravity is the only force, horizontal momentum is perfectly conserved.
- **trap**: Forgetting to assign signs to velocities. Momentum is a vector; a body moving left has negative momentum if right is positive.
- **ncert**: NCERT Physics XI, 4.7 Conservation of Momentum

![figure](bakeoff/r2-gemini-05.webp)

### claude-haiku-5-5 (checked by gemini-3-flash-preview)
**Isolated system: total momentum stays constant**: With no net external force, mutual forces change individual momenta but total momentum of the system stays the same, in elastic and inelastic collisions.

If a system has no external force, the mutual forces between its parts come in equal and opposite pairs. Each pair changes the momenta of the two bodies by equal and opposite amounts over the same time, so the total momentum cannot change. This holds for a gun and bullet, two colliding balls, or any isolated system. For a gun, the bullet gains momentum p and the gun gains -p, so the recoil momentum equals the bullet's in magnitude. The result holds for elastic and inelastic collisions alike; elastic collisions add the condition that kinetic energy is conserved. Momentum is a vector, so apply conservation component by component. A system with significant external forces, such as friction, is not isolated.

- **formula**: p_before = p_after (isolated)
- **example**: A gun of mass 3 kg fires a 0.02 kg bullet at 300 m/s. Initial momentum = 0. Final: 0.02 x 300 + 3 x V = 0, so V = -6/3 = -2 m/s. The gun recoils at 2 m/s, opposite to the bullet.
- **shortcut**: Write total momentum before = total after, take one direction as positive, and remember a system at rest starts with zero momentum.
- **insight**: Momentum conservation works even when the forces are unknown: the bullet's force on the gun never has to be computed, yet the recoil follows from the mass ratio alone.
- **trap**: Using energy or equal speeds. Recoil speed is not the bullet speed; it is m_b v_b / m_g, so a light bullet and heavy gun recoil slowly.
- **ncert**: NCERT Physics XI, 4.7 Conservation of Momentum

![figure](bakeoff/r2-haiku-05.webp)

## 6. (4.8) Equilibrium of a particle under three concurrent forces

### gemini-3-flash-preview (checked by claude-haiku-5-5)
**Equilibrium of a particle: vanishing net force**: A particle is in equilibrium if the vector sum of all external forces is zero. It can be at rest or in uniform motion.

Equilibrium refers to a state where the net external force is zero, leading to zero acceleration according to the first law. For concurrent forces (those acting at a single point), equilibrium implies that their vector sum forms a closed polygon. For three forces, they must form a closed triangle. Mathematically, the sum of components along the x, y, and z axes must each independently vanish. Note that equilibrium does not imply the body is at rest; it only implies that the velocity is constant. For extended rigid bodies, equilibrium further requires that the net torque is zero to prevent rotation.

- **formula**: \sum \vec{F}_i = 0 \implies \vec{a} = 0
- **example**: A 6 kg mass hangs by a rope. A horizontal 50 N force pulls the rope's midpoint. At equilibrium, the vertical tension component T cosθ = 60 N (weight) and the horizontal T sinθ = 50 N. Dividing gives tanθ = 5/6 = 0.833, so θ = tan⁻¹(0.833) ≈ 40°.
- **shortcut**: Lami's Theorem for 3 forces: F₁/sinα = F₂/sinβ = F₃/sinγ, where each angle is between the other two forces.
- **insight**: Equilibrium is a state of 'no change'. If a particle is already moving at 5 m/s and the forces on it balance out, it will keep moving at 5 m/s forever.
- **trap**: Assuming equilibrium always means the object is at rest. It could also be in uniform linear motion.
- **ncert**: NCERT Physics XI, 4.8 Equilibrium of a Particle

![figure](bakeoff/r2-gemini-06.webp)

### claude-haiku-5-5 (checked by gemini-3-flash-preview)
**Concurrent forces in equilibrium form a closed triangle**: A particle is in equilibrium when the vector sum of concurrent forces is zero; the third force must equal and oppose the resultant of the other two.

A particle is in equilibrium when the net external force on it is zero, so it stays at rest or moves uniformly. Two forces balance only if they are equal and opposite. For three concurrent forces, F1 + F2 + F3 = 0, so the resultant of any two equals the third in magnitude and is opposite in direction. Drawn tip to tail, the three arrows form a closed triangle, and for n forces a closed polygon. In practice, resolve each force into components: the sum of x-components and the sum of y-components are each zero, giving two equations. This works because a particle has no size and so no torque to balance. Extended bodies also need zero net torque. Always draw a free-body diagram so no force is missed.

- **formula**: F1 + F2 + F3 = 0
- **example**: A particle has F1 = 3 N east and F2 = 4 N north. For equilibrium F3 = -(F1 + F2) = (-3, -4) N. Magnitude |F3| = sqrt(9 + 16) = 5 N. Direction: 180 + 53.13 = 233.1 deg from +x, i.e. 53.1 deg below the negative x-axis.
- **shortcut**: Use 3-4-5 or 5-12-13 triangles to find the third force quickly. The closed-triangle picture gives magnitude and direction without components.
- **insight**: Three equal forces at 120 degrees balance. This is why a ring pulled by three equal cords at 120 degrees sits still at its centre.
- **trap**: Adding the magnitudes of the forces to find the third force. Equilibrium needs the vector sum to be zero, so F3 = -(F1 + F2), not F1 + F2.
- **ncert**: NCERT Physics XI, 4.8 Equilibrium of a Particle

![figure](bakeoff/r2-haiku-06.webp)
- **script problems**: core 130 words

## 7. (4.9) Static, limiting and kinetic friction

### gemini-3-flash-preview (checked by claude-haiku-5-5)
**Friction: static, limiting and kinetic regimes**: Friction opposes relative motion. Static friction is self-adjusting up to a limit; kinetic friction is smaller and constant.

Friction is the contact force component parallel to the surface. (1) Static friction (fs) matches the applied force to prevent sliding; it is self-adjusting. (2) Limiting friction (fs,max = μsN) is the maximum possible static friction. (3) Kinetic friction (fk = μkN) acts once sliding begins. Experimental evidence shows μk is typically less than μs. Friction depends on surface roughness and the normal force N, but is independent of the apparent area of contact. It results from microscopic bonds between surface irregularities. While it dissipates energy, friction is essential for walking and driving.

- **formula**: f_s \le \mu_s N, \quad f_k = \mu_k N
- **example**: A 5 kg block (μs=0.4, μk=0.3) is on a floor. N = 50 N. Max static friction = 0.4 × 50 = 20 N. If pushed with 10 N, friction is 10 N (static). If pushed with 25 N, it slides and friction is 0.3 × 50 = 15 N (kinetic).
- **shortcut**: Friction always opposes the RELATIVE motion between surfaces. It can actually cause a body to move (like a box on an accelerating truck).
- **insight**: Rolling friction is much smaller than sliding friction, which is why the invention of the wheel was a turning point in history.
- **trap**: Using f = μsN for every stationary case. μsN is only the maximum possible value; actual static friction equals the applied force.
- **ncert**: NCERT Physics XI, 4.9 Common Forces in Mechanics

![figure](bakeoff/r2-gemini-07.webp)

### claude-haiku-5-5 (checked by gemini-3-flash-preview)
**Static friction adjusts up to μs N; then kinetic takes over**: Static friction matches the applied force up to μs N. Once sliding starts, kinetic friction μk N, usually smaller, opposes relative motion.

Friction is the component of contact force parallel to the surfaces, opposing impending or actual relative motion. Static friction has no fixed value: it equals the applied force, as long as that force stays below its limit f_s,max = μs N. Beyond this limit the body slides, and friction drops to kinetic friction f_k = μk N. This is independent of contact area and nearly independent of speed. Since μk is less than μs, a body starting to move needs more push than one already sliding. These laws are empirical and approximate, but very useful. Friction opposes relative motion, not motion itself: a box in an accelerating train is pushed forward by friction from the floor. Once sliding, the acceleration is (F - f_k)/m.

- **formula**: f_s <= μs N ; f_k = μk N
- **example**: A 5 kg block on a floor, μs = 0.4, μk = 0.3, g = 10 m/s^2. N = 50 N, so f_s,max = 20 N. Push 15 N: friction = 15 N and the block stays at rest. Push 25 N: it slides, f_k = 0.3 x 50 = 15 N, net = 25 - 15 = 10 N, a = 10/5 = 2 m/s^2.
- **shortcut**: Assume static friction equals the applied force and check it is below μs N. If it exceeds the limit, use μk N and the net force F minus f_k.
- **insight**: Static friction is a reaction that grows to match the push, until it reaches μs N. Then the surfaces give way and the lower kinetic value takes over.
- **trap**: Using μs N for a body at rest under a small push. Static friction equals the applied force; μs N is only its maximum.
- **ncert**: NCERT Physics XI, 4.9 Common Forces in Mechanics

![figure](bakeoff/r2-haiku-07.webp)
- **script problems**: core 124 words

## 8. (4.9) Block on a rough incline and the angle of repose ⚑ exemplar idea

### gemini-3-flash-preview (checked by claude-haiku-5-5)
**Block on a rough incline and the angle of repose**: The angle of repose is the maximum slope angle where a block stays at rest. It occurs when tanθ = μs.

On a slope of angle θ, gravity is resolved into mg sinθ down the slope and mg cosθ perpendicular to it. The surface supports the block with a normal force N = mg cosθ. Static friction fs = mg sinθ prevents sliding. As θ increases, fs grows until it hits its limit μsN. The 'angle of repose' θr is where sliding is about to begin: mg sinθr = μs(mg cosθr), which simplifies to tanθr = μs. This angle is independent of the block's mass. If the incline exceeds θr, the block accelerates down at a = g(sinθ - μk cosθ).

- **formula**: \mu_s = \tan \theta_{repose}
- **example**: A 4 kg block is placed on a plane. The plane is tilted until at 15°, the block just begins to slide. The coefficient of static friction is μs = tan 15° = 0.27. Note that the mass (4 kg) does not affect this result.
- **shortcut**: Slips if tanθ > μs. If it stays at rest, friction is exactly mg sinθ, not μs mg cosθ.
- **insight**: The angle of repose explains why a pile of dry sand always forms a specific slope. If the pile were steeper, gravity would overcome friction and the sand would slide.
- **trap**: Writing N = mg on a slope. The normal force is only the component of weight perpendicular to the surface: mg cosθ.
- **ncert**: NCERT Physics XI, 4.9 Common Forces in Mechanics

![figure](bakeoff/r2-gemini-08.webp)

### claude-haiku-5-5 (checked by gemini-3-flash-preview)
**Angle of repose: tan θ = μs for a block on an incline**: A block stays put while mg sin θ is at most μs mg cos θ. The critical angle, where tan θ = μs, is the angle of repose and does not depend on mass.

On an incline, gravity splits into mg sin θ down the slope and mg cos θ into the surface. The normal force is N = mg cos θ, not mg. Static friction acts up the slope and adjusts itself to f_s = mg sin θ, up to f_max = μs mg cos θ. The block stays at rest while mg sin θ is at most μs mg cos θ, that is, tan θ is at most μs. The critical angle where it just slips, tan θ = μs, is the angle of repose, and it depends only on the surfaces. Beyond it the block slides, and kinetic friction μk mg cos θ acts up the slope, so the acceleration is g(sin θ - μk cos θ).

- **formula**: tan θ_repose = μs
- **example**: A 4 kg block, μs = 0.5, g = 10 m/s^2, incline 20 deg. mg sin 20 = 40 x 0.342 = 13.7 N. Max friction = μs mg cos 20 = 0.5 x 40 x 0.940 = 18.8 N. Since 13.7 < 18.8, the block stays at rest. Critical angle: tan θ = 0.5, θ = 26.6 deg.
- **shortcut**: Compare tan θ with μs in one step. Mass cancels, so never plug mass into the critical angle.
- **insight**: Friction on a slope is self-adjusting: zero on a flat table, growing with the slope until its limit. The block stays stable on any gentle enough incline.
- **trap**: Taking the normal force as mg on a slope. N = mg cos θ, and using mg gives wrong friction and a wrong angle of repose.
- **ncert**: NCERT Physics XI, 4.9 Common Forces in Mechanics

![figure](bakeoff/r2-haiku-08.webp)
- **script problems**: core 126 words

## 9. (4.10) Maximum safe speed on a banked road with friction

### gemini-3-flash-preview (checked by claude-haiku-5-5)
**Maximum safe speed on flat and banked roads**: Banking uses the normal force to provide centripetal acceleration, allowing for higher safe speeds and reduced tyre wear.

A car turning a curve of radius R requires a centripetal force mv²/R. On a flat road, only friction provides this, limiting speed to v = √(μsRg). On a banked road (angle θ), the normal force is tilted. Its horizontal component (N sinθ) helps provide the centripetal force, reducing reliance on friction. The 'optimum speed' v₀ = √(Rg tanθ) is where friction is zero, minimizing tyre wear. The maximum permissible speed vmax is reached when friction acts down the slope at its limiting value. Banking is crucial for high-speed racetracks and highway curves.

- **formula**: v_{max} = \sqrt{Rg \frac{\mu_s + \tan\theta}{1 - \mu_s \tan\theta}}
- **example**: For a 300 m radius track banked at 15° with μs = 0.2 and g = 9.8 m/s²: (a) Optimum speed v₀ = √(300 × 9.8 × tan 15°) = 28.1 m/s. (b) Max speed vmax = √(300 × 9.8 × (0.2+0.268)/(1-0.2×0.268)) = 38.1 m/s.
- **shortcut**: At optimum speed (no friction), the horizontal component of normal force N sinθ equals the required centripetal force mv²/R.
- **insight**: Banking acts like a wedge that 'pushes' the car toward the center of the turn, making the curve safer even if the road is slippery.
- **trap**: Assuming N = mg cosθ. In circular motion, N must balance both gravity and provide centripetal acceleration, so N cosθ = mg + f sinθ.
- **ncert**: NCERT Physics XI, 4.10 Circular Motion

![figure](bakeoff/r2-gemini-09.webp)

### claude-haiku-5-5 (checked by gemini-3-flash-preview)
**Max speed on a banked road with friction**: On a banked curve with friction, v_max^2 = Rg(tan θ + μs)/(1 - μs tan θ). This is larger than the flat-road limit.

On a banked road, the normal force has a horizontal component that supplies centripetal force, and friction adds to it. For the fastest safe speed, friction acts down the slope, opposing the car's tendency to slide up and outward. Vertically, N cos θ = mg + f sin θ. Horizontally, N sin θ + f cos θ = mv^2/R. With f = μs N, these give v_max^2 = Rg(tan θ + μs)/(1 - μs tan θ). With μs = 0, the speed v0 = sqrt(Rg tan θ) needs no friction at all, which is why racetracks are banked. The formula is valid only while μs tan θ is less than 1. The mass cancels, so the answer does not depend on the car's weight.

- **formula**: v_max^2 = Rg(tanθ+μs)/(1-μs tanθ)
- **example**: R = 100 m, θ = 15 deg, μs = 0.2, g = 10 m/s^2, tan 15 = 0.268. Numerator: 0.268 + 0.2 = 0.468. Denominator: 1 - 0.2 x 0.268 = 0.946. v^2 = 1000 x 0.468/0.946 = 494.7 m^2/s^2. v_max = 22.2 m/s, about 80 km/h.
- **shortcut**: Mass cancels. For the minimum safe speed, replace μs by -μs in the maximum formula; friction then acts up the slope.
- **insight**: Banking lets the road's normal force do most of the work. At v0 the car needs no friction, which reduces tyre wear.
- **trap**: Taking friction up the slope at maximum speed. At maximum speed friction acts down the slope; up-slope friction gives the minimum-speed formula.
- **ncert**: NCERT Physics XI, 4.10 Circular Motion

![figure](bakeoff/r2-haiku-09.webp)
- **script problems**: core 124 words

## 10. (4.11) Two blocks connected by a string over a pulley (block on a table, one hanging) ⚑ exemplar idea

### gemini-3-flash-preview (checked by claude-haiku-5-5)
**Connected blocks: solving problems with FBDs**: Analyze systems by isolating each body in a Free Body Diagram (FBD) and applying F = ma to each. For one string, a and T are the same.

To solve mechanics problems, treat parts of an assembly as 'systems'. (1) Identify all external forces: weight, normal reaction, and tension. (2) Draw a Free Body Diagram for each block. (3) Apply Newton's second law. For a light, inextensible string over a smooth pulley, the acceleration (a) and tension (T) are uniform throughout. For a hanging mass m₂ pulling a block m₁ on a rough table: the equations are m₂g - T = m₂a and T - f = m₁a. Adding these eliminates T to find the system acceleration. This systematic approach is the foundation for solving any multi-body problem.

- **formula**: a = \frac{\text{Net Pulling Force}}{\text{Total Mass}}
- **example**: m₁ = 20 kg on a table (μk=0.04), m₂ = 3 kg hanging. g = 10 m/s². Net pulling force = m₂g - friction = 30 - (0.04 × 200) = 22 N. Total mass = 23 kg. Acceleration a = 22/23 ≈ 0.96 m/s². Tension T = 30 - 3(0.96) = 27.1 N.
- **shortcut**: For a single string system: a = (Total Pulling Weight - Opposing Friction) / (Sum of all masses). Then find T using a single FBD.
- **insight**: Tension is a 'pulling' force that acts equally on both ends of a light string. It mediates the transfer of force from one body to another.
- **trap**: Using μk times m₂g for friction; friction acts on the table block and equals μk·m₁g, opposing its motion.
- **ncert**: NCERT Physics XI, 4.11 Solving Problems in Mechanics

![figure](bakeoff/r2-gemini-10.webp)
- checker flag on **trap**: Forgetting friction on the hanging block is not a common error; the real mistake is computing friction wrongly. (was: Forgetting that friction only acts on blocks in contact with a surface. For the hanging block, only gravity and tension apply.)

### claude-haiku-5-5 (checked by gemini-3-flash-preview)
**Two blocks over a pulley: common a and tension**: For a light string over a smooth pulley, both bodies share one acceleration a = m2 g/(m1 + m2), and tension T = m1 a on a frictionless table.

Model the string as light and inextensible and the pulley as smooth. The string then transmits the same tension T on both sides, and both bodies have the same magnitude of acceleration. Apply the second law to each body separately using its own free-body diagram, then solve the two equations together. For a block m1 on a frictionless table pulled by a hanging mass m2: for m1, T = m1 a; for m2, m2 g - T = m2 a. Adding gives a = m2 g/(m1 + m2) and T = m1 m2 g/(m1 + m2). With table friction, subtract f_k = μk m1 g from the tension equation for m1. If the string has mass, the tension varies along its length.

- **formula**: a = m2 g/(m1+m2), T = m1 a
- **example**: m1 = 4 kg on a frictionless table, m2 = 2 kg hanging, g = 10 m/s^2. a = 20/6 = 3.33 m/s^2. T = m1 a = 4 x 3.33 = 13.3 N. Check with the hanging block: m2 g - T = 20 - 13.3 = 6.7 N = m2 a = 2 x 3.33 = 6.7 N.
- **shortcut**: Write one equation per body: T = m1 a and m2 g - T = m2 a. Adding them eliminates T in one line.
- **insight**: T is less than m2 g because the hanging mass accelerates. As m1 grows large, a shrinks and T approaches m2 g.
- **trap**: Using T = m2 g. T is the tension, not the hanging weight, because the hanging mass is also accelerating.
- **ncert**: NCERT Physics XI, 4.11 Solving Problems in Mechanics

![figure](bakeoff/r2-haiku-10.webp)
- **script problems**: core 122 words
