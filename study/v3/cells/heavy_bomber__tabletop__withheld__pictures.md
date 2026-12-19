You are building a simulation-ready MuJoCo model of a twin-engine propeller bomber. Its shape comes from the pictures; you choose its physical parameters and joint travel.

Look at these four pictures of the machine first (front, left side, back, right side), and open every one of them:
- function_params/v3/pics/heavy_bomber/front.jpg
- function_params/v3/pics/heavy_bomber/side.jpg
- function_params/v3/pics/heavy_bomber/back.jpg
- function_params/v3/pics/heavy_bomber/side_right.jpg
Do not open, list or search any other file or folder. Before the JSON, write one line: "seen: <one colour word for each picture>".

This is a 0.3 m long tabletop miniature of the machine (scale 1:93), built to be filmed as a moving model.

Proxy: one rigid airframe body and three landing gears (nose, left main, right main). Each gear is a vertical slide joint (the oleo strut) with a linear spring and a linear damper, carrying a freely spinning wheel (each main gear's two wheels act as one wheel).
Strut position q: 0 in the pictured pose, taken as the machine standing on its wheels; positive when the wheel moves up (strut compressing). You set the travel: bump_m is how far the wheel can move up from the pictured pose before the strut bottoms or the tyre hits the airframe; droop_m is how far it can extend down from the pictured pose.

Give these values as JSON, one number each (no ranges):
{"total_mass_kg": , "gear_unsprung_mass_kg": {"nose": , "main": }, "nose": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": , "bump_m": , "droop_m": }, "main": {...} (each main gear), "rationale": "one or two sentences"}
springref_m is MuJoCo's springref: the joint position q at which the spring force is zero.

Answer with the JSON object only, in a ```json block.
