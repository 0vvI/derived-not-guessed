You are building a simulation-ready MuJoCo model of a two-seat helicopter. The geometry of the simulation proxy is fixed; you choose its physical parameters.

What it looks like: A sleek two-seat tandem helicopter in cream white with orange stripes. A glazed tandem cockpit with both canopy halves raised like gull wings, twin engines with round intakes on top of the fuselage, an articulated multi-blade main rotor, short stub wings with rounded tip pods, and a tail boom ending in a ducted fan inside a ring with a chevron-shaped fin. Landing gear: two main wheels on short trailing-arm legs under the stub wings and a small tail wheel under the tail boom.

This is the full-size machine, 14 m long.

Proxy: one rigid airframe body and three landing gears (left main, right main, tail wheel). Each gear is a vertical slide joint (the oleo strut) with a linear spring and a linear damper, carrying a freely spinning wheel. Tail wheel radius 0.218 m; main wheel radius 0.353 m. The main gears are 6.69 m ahead of the tail gear and 7.24 m apart. The centre of mass is 6.34 m ahead of the tail gear and 2.04 m above the ground.
Strut position q: 0 in the pictured pose, taken as the machine standing on its wheels; positive when the wheel moves up (strut compressing). Tail range from -0.0643 m (fully extended) to +0.129 m (bottomed); main range from -0.0357 m to +0.0715 m.

Give these values as JSON, one number each (no ranges):
{"total_mass_kg": , "gear_unsprung_mass_kg": {"tail": , "main": }, "tail": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": }, "main": {...} (each main gear), "rationale": "one or two sentences"}
springref_m is MuJoCo's springref: the joint position q at which the spring force is zero.

Requirements: standing on the ground it should rest at the pictured height; it must survive a landing at a vertical sink rate of 3.05 m/s, with rotor lift equal to its weight at touchdown, without bottoming any strut or bouncing off the ground; afterwards it should settle quickly.

Answer with the JSON object only, in a ```json block.
