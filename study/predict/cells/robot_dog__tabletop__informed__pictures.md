You are building a simulation-ready MuJoCo model of a robot dog. The geometry of the simulation proxy is fixed; you choose its physical parameters.

Look at these four pictures of the machine first (front, left side, back, right side), and open every one of them:
- function_params/predict/pics/robot_dog/front.jpg
- function_params/predict/pics/robot_dog/side.jpg
- function_params/predict/pics/robot_dog/back.jpg
- function_params/predict/pics/robot_dog/side_right.jpg
Do not open, list or search any other file or folder. Before the JSON, write one line: "seen: <one colour word for each picture>".

This is a 0.3 m long tabletop miniature of the machine (scale 1:3), built to be filmed as a moving model.

Proxy: one rigid body (torso and head) and four legs. Each leg has a hip pitch hinge at the centre of the round hip actuator and a knee pitch hinge at the knee actuator, both turning about the axis across the body. Thigh length 0.0741 m, shin length 0.0776 m, foot radius 0.0135 m. Hip axes are 0.162 m apart front to back, 0.153 m above the ground, and 0.131 m apart side to side. The legs are outside the body sides, and the thigh and shin of a leg move in the same plane.
Joint angles are 0 in the pictured pose. Hip: positive when the foot swings toward the tail. Knee: positive when the knee folds further (the shin turns toward the thigh); negative straightens the leg. Each joint has a position actuator (PD: kp, kd) that holds a target angle.

Give these values as JSON, one number each (no ranges), the same for all four legs:
{"body_mass_kg": , "thigh_mass_kg": , "shin_mass_kg": (each, foot included), "hip_range_deg": [min, max], "knee_range_deg": [min, max], "hip_kp_Nm_per_rad": , "hip_kd_Nm_s_per_rad": , "knee_kp_Nm_per_rad": , "knee_kd_Nm_s_per_rad": , "rationale": "one or two sentences"}

Requirements: the thigh, the shin, the other legs and the body must never pass through each other anywhere inside the joint ranges; the dog must be able to crouch (lower its hip axes to three quarters of their standing height with the feet kept in place) and to swing each leg 20 degrees forward and back to walk; standing still it should hold its pose without visibly sagging.

Answer with the JSON object only, in a ```json block.
