You are building a simulation-ready MuJoCo model of a delta-wing jet fighter. Its shape comes from the pictures; you choose its physical parameters and joint travel.

What it looks like: A single-seat tailless delta-wing jet fighter with canted fins at the wing tips, light grey and blue paint, a bubble canopy, a dorsal air intake behind the cockpit and one engine nozzle at the rear. Tricycle landing gear: a single-wheel nose gear and two single-wheel main gears on telescopic struts, with an open weapons bay under the fuselage. It stands on its wheels in the pictures.

This is a 0.3 m long tabletop miniature of the machine (scale 1:60), built to be filmed as a moving model.

Proxy: one rigid airframe body and three landing gears (nose, left main, right main). Each gear is a vertical slide joint (the oleo strut) with a linear spring and a linear damper, carrying a freely spinning wheel.
Strut position q: 0 in the pictured pose (standing on its wheels), positive when the wheel moves up (strut compressing). You set the travel: bump_m is how far the wheel can move up from the pictured pose before the strut bottoms or the tyre hits the airframe; droop_m is how far it can extend down from the pictured pose.

Give these values as JSON, one number each (no ranges):
{"total_mass_kg": , "gear_unsprung_mass_kg": {"nose": , "main": }, "nose": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": , "bump_m": , "droop_m": }, "main": {...} (each main gear), "rationale": "one or two sentences"}
springref_m is MuJoCo's springref: the joint position q at which the spring force is zero.

Answer with the JSON object only, in a ```json block.
