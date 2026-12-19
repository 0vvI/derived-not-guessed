You are building a simulation-ready MuJoCo model of a twin-engine propeller bomber. Its shape comes from the pictures; you choose its physical parameters and joint travel.

What it looks like: A large twin-engine propeller bomber in olive-drab and sand camouflage. A long fuselage with a glazed, framed nose and a dorsal gun turret, a high straight wing with two engine nacelles, each driving a four-blade pusher propeller behind the wing, and a tailplane with twin fins. The bomb bay under the fuselage is open, and two bombs hang just below it, released. Tricycle landing gear: a single-wheel nose gear and two main gears under the engine nacelles, each with two wheels side by side.

This is a 0.3 m long tabletop miniature of the machine (scale 1:93), built to be filmed as a moving model.

Proxy: one rigid airframe body and three landing gears (nose, left main, right main). Each gear is a vertical slide joint (the oleo strut) with a linear spring and a linear damper, carrying a freely spinning wheel (each main gear's two wheels act as one wheel).
Strut position q: 0 in the pictured pose, taken as the machine standing on its wheels; positive when the wheel moves up (strut compressing). You set the travel: bump_m is how far the wheel can move up from the pictured pose before the strut bottoms or the tyre hits the airframe; droop_m is how far it can extend down from the pictured pose.

Give these values as JSON, one number each (no ranges):
{"total_mass_kg": , "gear_unsprung_mass_kg": {"nose": , "main": }, "nose": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": , "bump_m": , "droop_m": }, "main": {...} (each main gear), "rationale": "one or two sentences"}
springref_m is MuJoCo's springref: the joint position q at which the spring force is zero.

Answer with the JSON object only, in a ```json block.
