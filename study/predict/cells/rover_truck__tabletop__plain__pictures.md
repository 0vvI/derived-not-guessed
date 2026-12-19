You are building a simulation-ready MuJoCo model of a six-wheel expedition truck. The geometry of the simulation proxy is fixed; you choose its physical parameters.

Look at these four pictures of the machine first (front, left side, back, right side), and open every one of them:
- function_params/predict/pics/rover_truck/front.jpg
- function_params/predict/pics/rover_truck/side.jpg
- function_params/predict/pics/rover_truck/back.jpg
- function_params/predict/pics/rover_truck/side_right.jpg
Do not open, list or search any other file or folder. Before the JSON, write one line: "seen: <one colour word for each picture>".

This is a 0.3 m long tabletop miniature of the machine (scale 1:23), built to be filmed as a moving model.

Proxy: one rigid chassis body and six wheels. Each wheel hangs on a vertical slide joint (its suspension) with a linear spring and a linear damper, and spins freely on its axle. Wheel radius 0.0238 m, wheel width 0.0234 m, track width 0.0822 m. Axle positions along the vehicle, measured from the front axle: front 0, middle 0.115 m, rear 0.165 m. The centre of mass is 0.0755 m behind the front axle and 0.0657 m above the ground.
Suspension joint position q: 0 in the pictured pose, positive when the wheel moves up toward the body. Range: from -0.00399 m (full droop, wheel hanging) to +0.00798 m (bump stop).

Give these values as JSON, one number each (no ranges):
{"total_mass_kg": , "wheel_mass_kg": (each wheel, unsprung), "axles": {"front": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": }, "middle": {...}, "rear": {...}}, "rationale": "one or two sentences"}
springref_m is MuJoCo's springref: the joint position q at which the spring force is zero. Values are per wheel (each axle has two wheels).

Answer with the JSON object only, in a ```json block.
