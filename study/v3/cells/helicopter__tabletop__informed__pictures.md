You are building a simulation-ready MuJoCo model of a two-seat helicopter. The geometry of the simulation proxy is fixed; you choose its physical parameters.

Look at these four pictures of the machine first (front, left side, back, right side), and open every one of them:
- function_params/v3/pics/helicopter/front.jpg
- function_params/v3/pics/helicopter/side.jpg
- function_params/v3/pics/helicopter/back.jpg
- function_params/v3/pics/helicopter/side_right.jpg
Do not open, list or search any other file or folder. Before the JSON, write one line: "seen: <one colour word for each picture>".

This is a 0.3 m long tabletop miniature of the machine (scale 1:47), built to be filmed as a moving model.

Proxy: one rigid airframe body and three landing gears (left main, right main, tail wheel). Each gear is a vertical slide joint (the oleo strut) with a linear spring and a linear damper, carrying a freely spinning wheel. Tail wheel radius 0.00468 m; main wheel radius 0.00757 m. The main gears are 0.143 m ahead of the tail gear and 0.155 m apart. The centre of mass is 0.136 m ahead of the tail gear and 0.0437 m above the ground.
Strut position q: 0 in the pictured pose, taken as the machine standing on its wheels; positive when the wheel moves up (strut compressing). Tail range from -0.00138 m (fully extended) to +0.00276 m (bottomed); main range from -0.000766 m to +0.00153 m.

Give these values as JSON, one number each (no ranges):
{"total_mass_kg": , "gear_unsprung_mass_kg": {"tail": , "main": }, "tail": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": }, "main": {...} (each main gear), "rationale": "one or two sentences"}
springref_m is MuJoCo's springref: the joint position q at which the spring force is zero.

Requirements: standing on the ground it should rest at the pictured height; it must survive a landing at a vertical sink rate of 0.446 m/s, with rotor lift equal to its weight at touchdown, without bottoming any strut or bouncing off the ground; afterwards it should settle quickly.

Answer with the JSON object only, in a ```json block.
