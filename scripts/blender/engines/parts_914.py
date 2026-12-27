"""The real parts inside the Rotax 914 model (D122). The object names of the master are wrong in most places (its "cylinder heads" are the
intake pipes, its "turbo compressor 6" is the airbox), so parts are named here by object, or by where a loose piece stands, after the
Rotax illustrated parts catalogue 912/914 (Bing carburettors, airbox, turbo, coolant and oil system) and the look of each piece.
Millimetres. Cylinders 1 and 3 are on the -Y side. Pieces that match nothing go to the part they touch."""
import re

OBJECTS = [(re.compile("^(Rotax914_)?(" + rx + r")(\.\d+)?$"), part) for rx, part in (
    (r"Crankcase_Block", "crankcase"),
    *((rf"Plumbing_Exhaust_{n}", f"rocker_cover_{c}") for n, c in ((50, 1), (52, 2), (49, 3), (51, 4))),
    (r"Turbo_Compressor_7", "turbocharger"), (r"Turbo_Compressor_15", "muffler"), (r"Turbo_Compressor_6", "airbox"), (r"Turbo_Compressor_44", "boost_pipes"),
    (r"Turbo_Compressor_8", "expansion_tank"), (r"Turbo_Turbine_Exhaust_34", "starter"), (r"Turbo_Turbine_Exhaust_(72|77)", "ignition_housing"),
    (r"Turbo_Turbine_Exhaust_9|Rocker_Cover_Red_27", "carburettor_1"), (r"Turbo_Turbine_Exhaust_11|Rocker_Cover_Red_29", "carburettor_2"),
    (r"Turbo_Turbine_Exhaust_12|Turbo_Turbine_Exhaust_73", "ignition_modules"),
    (r"Turbo_Turbine_Exhaust_(22|25|42|45)", "coolant_hoses"), (r"Turbo_Turbine_Exhaust_41", "water_pump"),
    (r"Turbo_Turbine_Exhaust_28", "exhaust_pipe_3"), (r"Turbo_Turbine_Exhaust_40", "exhaust_collector"),
    (r"Starter_Motor_14", "exhaust_pipe_1"), (r"Starter_Motor_13", "exhaust_pipe_2"), (r"Turbo_Compressor_17", "exhaust_pipe_3"), (r"Starter_Motor_10", "exhaust_pipe_4"),
    (r"Cylinder_Head_[1-4]", "intake_manifold"),
    (r"Intake_Manifold_(18|19|20|23)|Plumbing_Exhaust_(30|37|38|39)", "ignition_cables"),
    (r"Plumbing_Exhaust_(32|35)", "spark_plugs_1"), (r"Intake_Manifold_26|Plumbing_Exhaust_56", "spark_plugs_2"),
    (r"Intake_Manifold_21|Plumbing_Exhaust_31", "spark_plugs_3"), (r"Plumbing_Exhaust_(33|47)", "spark_plugs_4"),
    (r"Plumbing_Exhaust_(43|46|53|59|60|61|66)", "coolant_hoses"),
    (r"Plumbing_Exhaust_36", "oil_filter"), (r"Plumbing_Exhaust_57|Gearbox_Front_(55|101)|Fitting_Fastener_125", "oil_pump"),
    (r"Prop_Flange\.001", "gearbox"), (r"Prop_Flange", "prop_flange"),
)]
DROP = re.compile(r"^Sensor_|Placeholder")        # balls that once marked where a sensor would be: real sensors are added
HEAD_FROM = 166                                    # |y| where the barrel ends and the cylinder head begins
SEEDS = {                                          # pieces of the merged objects, by the middle of the piece
    "exhaust_pipe_3": [(-127.1, -212.4, -130.5)], "exhaust_pipe_1": [(-36.6, -143.7, -174.2), (-57.4, -140.9, -184.4)],
    "exhaust_pipe_2": [(-42.4, -25.0, -174.8), (-52.4, -73.8, -180.9)], "exhaust_pipe_4": [(-74.9, 31.7, -184.5), (-77.7, -38.7, -194.7)],
}
BOXES = [                                          # everything of the merged objects inside a box belongs to one part (low corner, high corner)
    ("water_pump", (-300, -110, -170), (-235, 80, -70)),
    ("drip_trays", (-400, -260, -20), (-180, -140, 52)), ("drip_trays", (-400, 140, -20), (-180, 260, 52)),
    ("carburettor_1", (-300, -270, 52), (-150, -140, 215)), ("carburettor_2", (-330, 140, 52), (-180, 270, 215)),
    ("ignition_modules", (-290, -150, 88), (-140, -25, 200)),
]
FINISH = {                                         # part -> finish; the master has one flat grey for nearly everything
    "crankcase": "cast", "gearbox": "cast_light", "prop_flange": "steel_dark", "cylinder_barrel": "cast", "cylinder_head": "cast", "rocker_cover": "paint_red",
    "turbocharger": "cast_dark", "muffler": "exhaust", "airbox": "cast_light", "boost_pipes": "rubber", "expansion_tank": "paint_black", "starter": "steel_dark",
    "ignition_housing": "paint_black", "carburettor": "cast", "ignition_modules": "plastic", "coolant_hoses": "rubber", "water_pump": "cast", "exhaust_pipe": "exhaust",
    "exhaust_collector": "exhaust", "intake_manifold": "cast", "ignition_cables": "rubber", "spark_plugs": "steel", "oil_filter": "paint_black", "oil_pump": "cast",
    "drip_trays": "machined",
}
SPECIAL = [(re.compile(r"Rocker_Cover_Red"), "cast_light"), (re.compile(r"Coolant_Line|Fitting_Fastener"), "zinc")]


def part_of(name, centre):
    """centre in millimetres; None: goes to the part it touches."""
    for rx, part in OBJECTS:
        if rx.match(name):
            return part
    for part, points in SEEDS.items():
        if any(max(abs(a - b) for a, b in zip(p, centre)) < 1.5 for p in points):
            return part
    if "Engine_Fittings" in name or "Exhaust_Plumbing" in name or "Coolant_Line" in name or "Fitting_Fastener" in name:
        for part, lo, hi in BOXES:
            if all(a <= c <= b for a, c, b in zip(lo, centre, hi)):
                return part
    return None


def finish_of(name, part):
    for rx, f in SPECIAL:
        if rx.search(name):
            return f
    return FINISH[re.sub(r"_[1-4]$", "", part)]
