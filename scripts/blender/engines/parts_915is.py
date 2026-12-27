"""The real parts inside the merged Rotax 915 iS model (D122). A part is named by one or more of its pieces: (x, y, z) is the middle of
a loose piece of the master model in metres. Names follow the Rotax illustrated parts catalogue 915 i A / C24, Ed. 0 Rev. 1:
fuel rails, injectors and pressure regulator p. 47, ignition coils p. 57, wastegate p. 44, water pump p. 59, oil pump p. 107.
Pieces that are not listed (screws, washers, clamps) go to the part they touch. Cylinders 1 and 3 are on the -Y side."""

BARREL = {1: (0.0, -.128, 0.0), 2: (-.032, .128, 0.0), 3: (-.115, -.128, 0.0), 4: (-.147, .128, 0.0)}

SEEDS = {
    **{f"cylinder_barrel_{n}": [p] for n, p in BARREL.items()},
    "cylinder_head_1": [(.005, -.21, -.004), (0.0, -.27, -.016)], "cylinder_head_2": [(-.027, .21, -.004), (-.032, .27, -.016)],
    "cylinder_head_3": [(-.12, -.21, -.004), (-.115, -.27, -.016)], "cylinder_head_4": [(-.152, .21, -.004), (-.147, .27, -.016)],
    "crankcase": [(-.074, -.068, .002), (-.074, .045, .002)],
    "ignition_housing": [(-.261, -.019, -.036)],
    "injector_1": [(-.039, -.244, .12), (-.009, -.241, .124), (-.053, -.235, .149), (-.016, -.23, .15)],
    "injector_2": [(-.071, .244, .12), (-.041, .241, .124), (-.052, .231, .152), (-.088, .233, .148)],
    "injector_3": [(-.106, -.241, .124), (-.076, -.244, .12), (-.108, -.231, .156), (-.07, -.237, .149)],
    "injector_4": [(-.138, .241, .124), (-.108, .244, .12), (-.146, .233, .154), (-.104, .235, .15)],
    "fuel_rail": [(-.089, .256, .099), (-.057, -.256, .099), (.01, 0.0, .158)],
    "fuel_rail_covers": [(-.057, -.265, .098), (-.089, .265, .098)],
    "fuel_pressure_regulator": [(-.171, .209, .092)],
    "ignition_coils": [(.015, -.182, .129), (-.017, .182, .129), (-.037, -.143, .168), (-.069, .143, .168)],
    "spark_plugs_1": [(-.011, -.224, -.069), (.027, -.234, .058)], "spark_plugs_2": [(-.043, .224, -.069), (-.004, .234, .058)],
    "spark_plugs_3": [(-.104, -.224, -.069), (-.143, -.234, .058)], "spark_plugs_4": [(-.136, .224, -.069), (-.173, .233, .058)],
    "intake_runners": [(-.099, .2, .133), (-.067, -.2, .133)],
    "airbox": [(-.208, .007, .184), (-.209, .007, .127), (-.133, -.129, .183), (-.165, .129, .183), (-.159, -.101, .193)],
    "sensor_manifold_pressure": [(-.349, -.057, .182), (-.349, .045, .18)],
    "sensor_charge_air_temp": [(-.345, .016, .179), (-.345, -.028, .18)],
    "throttle_body": [(-.227, -.162, .12), (-.234, -.131, .134)],
    "boost_pipes": [(-.272, -.257, .099), (-.331, -.293, .102), (-.227, -.202, .107)],
    "oil_filter": [(.075, .113, -.058)],
    "oil_pump": [(.075, .01, -.071), (.113, .003, -.081), (.099, .001, -.084)],
    "water_pump": [(-.277, -.012, -.118), (-.309, -.027, -.118)],
    "starter": [(-.286, -.116, 0.0)],
    "expansion_tank": [(-.039, .091, .134), (-.04, .083, .108), (-.042, .083, .187)],
    "exhaust_collector": [(-.112, -.112, -.216)],
    "exhaust_pipe_1": [(.048, -.176, -.083), (-.025, -.146, -.162)], "exhaust_pipe_2": [(.032, .125, -.099), (-.033, .049, -.199), (-.047, -.027, -.191)],
    "exhaust_pipe_3": [(-.189, -.208, -.062), (-.141, -.211, -.122), (-.103, -.193, -.16)], "exhaust_pipe_4": [(-.182, .125, -.092), (-.089, .049, -.185)],
    "muffler": [(-.212, .109, -.236), (-.213, .173, -.25), (-.212, .209, -.297), (-.213, -.037, -.247), (-.178, -.069, -.272)],
    "turbocharger": [(-.211, -.108, -.241), (-.24, -.208, -.233), (-.231, -.17, -.23), (-.248, -.201, -.235), (-.231, -.145, -.23), (-.234, -.089, -.172)],
    "wastegate": [(-.122, -.195, -.262), (-.184, -.085, -.307), (-.174, -.106, -.301), (-.196, -.07, -.263)],
    "coolant_hoses": [(-.222, .114, -.1), (-.161, .116, -.12), (-.147, -.128, -.115), (-.203, -.126, -.091), (-.206, -.131, -.091), (-.229, .12, -.104), (-.166, .124, -.117), (-.152, -.137, -.116)],
    "wiring_harness": [(-.235, .002, .152), (-.264, .122, .119), (-.277, .159, .127), (-.274, .155, .108), (-.27, .152, .089), (-.309, .114, .117), (-.307, .115, .101), (-.311, .114, .132)],
}

SEEDS["muffler"] += [(-.212, .087, -.247), (-.212, .25, -.369)]
SEEDS["coolant_hoses"] += [(-.185, .115, -.014), (-.062, -.064, .097), (-.239, -.119, .059), (-.127, -.041, .097)]
SEEDS["turbo_oil_lines"] = [(-.093, -.087, -.198), (-.056, -.095, -.119)]
SEEDS["pushrod_tubes"] = [(-.026, -.163, -.062), (-.121, .163, -.062), (-.006, .163, -.062)]
BY_MATERIAL = {"Enamel white": "engine_mount", "black hoes sheath": "ignition_cables"}          # nothing else in the model has these

WHOLE = {                                          # objects of the master model that already are one part
    "Air baffles": "air_baffles", "Ambient sensor": "ambient_sensor", "ECU": "ecu", "ECU_Harness_Clip_1": "ecu", "ECU_Harness_Clip_2": "ecu", "ECU_Mount_Bracket": "ecu",
    "ECU_Mount_Dowel_1": "ecu", "ECU_Mount_Dowel_2": "ecu", "Fusebox": "fusebox", "Intercooler": "intercooler", "Magnetovalve": "magneto_valve_block",
    "Oil tank": "oil_tank", "Overboost valve": "overboost_valve",
}
PROP_FLANGE_X = .215                               # pieces of the gearbox object in front of this are the propeller flange

GEARBOX_OBJECT = "Tranny"
SPEC = {"bore": 84, "stroke": 61, "rod": 104, "x": {1: 0.0, 2: -29.0, 3: -118.0, 4: -147.0}, "side": {1: -1, 2: 1, 3: -1, 4: 1}}     # mm; rod length representative
GLASS = ("crankcase", "gearbox", "ignition_housing", *(f"cylinder_barrel_{n}" for n in BARREL), *(f"cylinder_head_{n}" for n in BARREL))
VIEWS = {"close": (1, -1.1, .551), "front_right": (1, -1.1, .55), "rear_left": (-1, 1.1, .6), "inside": (.7, -1, .8)}
HIDE_IN = {"inside": (*GLASS, "air_baffles", "airbox", "engine_mount", "muffler", "intake_runners")}
FINISHES = [                                      # first match on the material name of the master wins
    (r"Enamel blue", "paint_blue"), (r"Enamel white", "paint_white"), (r"exhaust", "exhaust"), (r"Black iron", "paint_black"), (r"bolts|clamp", "zinc"),
    (r"Plastic black soft|Hose|sheath|hoes", "rubber"), (r"Plastic|Air baffles", "plastic"), (r"Metal shinier", "steel"), (r"Metal", "cast"), (r"", "plastic")]
OVERRIDE = {("turbocharger", "cast"): "cast_iron", ("oil_tank", "steel"): "machined", ("intercooler", "cast"): "machined", ("crankcase", "paint_black"): "paint_black",
            ("exhaust_collector", "steel"): "exhaust", ("muffler", "steel"): "machined", ("muffler", "cast"): "machined"}
