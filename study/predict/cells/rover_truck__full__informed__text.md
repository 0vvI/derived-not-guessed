You are building a simulation-ready MuJoCo model of a six-wheel expedition truck. The geometry of the simulation proxy is fixed; you choose its physical parameters.

What it looks like: A six-wheeled (6x6) off-road expedition truck. Forward cab with large square windows, a long boxy rear body with a roof rack, side ladder and a hinged rear door, sand-coloured paint, large knobbly off-road tyres on three axles (one at the front, a tandem pair at the rear), a coil-over shock absorber visible at each wheel, high ground clearance. It stands on flat ground in the pictures.

This is the full-size machine, 7 m long.

Proxy: one rigid chassis body and six wheels. Each wheel hangs on a vertical slide joint (its suspension) with a linear spring and a linear damper, and spins freely on its axle. Wheel radius 0.556 m, wheel width 0.546 m, track width 1.92 m. Axle positions along the vehicle, measured from the front axle: front 0, middle 2.69 m, rear 3.85 m. The centre of mass is 1.76 m behind the front axle and 1.53 m above the ground.
Suspension joint position q: 0 in the pictured pose, positive when the wheel moves up toward the body. Range: from -0.0931 m (full droop, wheel hanging) to +0.186 m (bump stop).

Give these values as JSON, one number each (no ranges):
{"total_mass_kg": , "wheel_mass_kg": (each wheel, unsprung), "axles": {"front": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": }, "middle": {...}, "rear": {...}}, "rationale": "one or two sentences"}
springref_m is MuJoCo's springref: the joint position q at which the spring force is zero. Values are per wheel (each axle has two wheels).

Requirements: parked on flat ground it should rest at the pictured ride height; it must drive off a 0.35 m ledge at 2.07 m/s and over a row of half-buried logs that stick up 0.21 m, without hitting the bump stops; after a bump it should settle quickly instead of bouncing.

Answer with the JSON object only, in a ```json block.
