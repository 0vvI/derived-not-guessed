You are building a simulation-ready MuJoCo model of a two-seat helicopter. Its shape comes from the pictures; you choose its physical parameters and joint travel.

What it looks like: A sleek two-seat tandem helicopter in cream white with orange stripes. A glazed tandem cockpit with both canopy halves raised like gull wings, twin engines with round intakes on top of the fuselage, an articulated multi-blade main rotor, short stub wings with rounded tip pods, and a tail boom ending in a ducted fan inside a ring with a chevron-shaped fin. Landing gear: two main wheels on short trailing-arm legs under the stub wings and a small tail wheel under the tail boom.

This is a 0.3 m long tabletop miniature of the machine (scale 1:47), built to be filmed as a moving model.

Proxy: one rigid airframe body and three landing gears (left main, right main, tail wheel). Each gear is a vertical slide joint (the oleo strut) with a linear spring and a linear damper, carrying a freely spinning wheel.
Strut position q: 0 in the pictured pose, taken as the machine standing on its wheels; positive when the wheel moves up (strut compressing). You set the travel: bump_m is how far the wheel can move up from the pictured pose before the strut bottoms or the tyre hits the airframe; droop_m is how far it can extend down from the pictured pose.

Give these values as JSON, one number each (no ranges):
{"total_mass_kg": , "gear_unsprung_mass_kg": {"tail": , "main": }, "tail": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": , "bump_m": , "droop_m": }, "main": {...} (each main gear), "rationale": "one or two sentences"}
springref_m is MuJoCo's springref: the joint position q at which the spring force is zero.

Answer with the JSON object only, in a ```json block.
