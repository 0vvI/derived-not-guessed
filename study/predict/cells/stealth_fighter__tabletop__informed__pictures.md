You are building a simulation-ready MuJoCo model of a delta-wing jet fighter. The geometry of the simulation proxy is fixed; you choose its physical parameters.

Look at these four pictures of the machine first (front, left side, back, right side), and open every one of them:
- function_params/predict/pics/stealth_fighter/front.jpg
- function_params/predict/pics/stealth_fighter/side.jpg
- function_params/predict/pics/stealth_fighter/back.jpg
- function_params/predict/pics/stealth_fighter/side_right.jpg
Do not open, list or search any other file or folder. Before the JSON, write one line: "seen: <one colour word for each picture>".

This is a 0.3 m long tabletop miniature of the machine (scale 1:60), built to be filmed as a moving model.

Proxy: one rigid airframe body and three landing gears. Each gear is a vertical slide joint (the oleo strut) with a linear spring and a linear damper, carrying a freely spinning wheel. Nose wheel radius 0.00602 m; main wheel radius 0.00887 m. The main gears are 0.114 m behind the nose gear and 0.0751 m apart. The centre of mass is 0.092 m behind the nose gear and 0.0428 m above the ground.
Strut position q: 0 in the pictured pose, positive when the wheel moves up (strut compressing). Nose range from -0.00306 m (fully extended) to +0.00612 m (bottomed); main range from -0.00459 m to +0.00917 m.

Give these values as JSON, one number each (no ranges):
{"total_mass_kg": , "gear_unsprung_mass_kg": {"nose": , "main": }, "nose": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": }, "main": {...} (each main gear), "rationale": "one or two sentences"}
springref_m is MuJoCo's springref: the joint position q at which the spring force is zero.

Requirements: standing on the ground it should rest at the pictured height; it must survive a landing at a vertical sink rate of 0.394 m/s, with wing lift equal to its weight at touchdown, without bottoming any strut or bouncing off the ground; afterwards it should settle quickly.

Answer with the JSON object only, in a ```json block.
