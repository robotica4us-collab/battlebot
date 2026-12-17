# 3 lb spinner rev B (design only, no G-code)

Changes from rev A:
1. Needle roller bearing support for the weapon. The Repeat 2812 shaft is fixed (dead shaft); the rotor and blade spin around it. So the bearing sits in a hardened steel hub bolted to the blade and runs on a hardened 8 mm shaft that replaces the Repeat Ti shaft. Above the hub: thrust washer / AXK0821 / washer, a 3 mm spacer, washer / AXK0821 / washer, then a collar and nut on the shaft. The two thrust bearings take up and down hits.
   - HK0810 drawn cup, 8 x 12 x 10 mm, limiting speed 17,700 rpm with grease (INA). At ~10,060 rpm (800kv) that is 1.76x margin; at ~16,350 rpm (1300kv) it is 1.08x, too thin. AXK0821 limiting speed 17,800 rpm: 1.77x at 800kv, 1.09x at 1300kv.
   - No top bridge. The blade sweeps a 254 mm circle and the chassis is 165 mm, so bridge posts would have to stand outside the blade circle, past the blade tips. They would hit opponents before the blade and add a lot of weight. The shaft stays held at the floor; the bearing carries blade/rotor side loads into the shaft above the blade.
2. Motor mount bracing: hub-motor boss enlarged to 2.0 in dia, plus two 8 mm ribs from beside the boss to the left and right walls.
3. Wheels inside the chassis: four wheel wells inside 1/4 in outer walls and front/back walls, open at the top and through the floor, so only the contact patch is exposed below. 0.0625 in floor clearance kept. Chassis is now 6.5 x 6.5 in.
   - Battery moved to the front bay, laid flat. ESCs and receiver moved to the rear bay. No interference.

Weight ~1306 g vs 1361 g (about 55 g margin). See bom_revB.csv.

DFM:
- Chassis: 1/2 in EM pocket and profile, 3/8 in EM well corners (R0.195), 1/4 in EM rib roots (R0.130), drills only. Setups: top, bottom, left and right sides for the drive-motor holes.
- Lid: 1/4 in EM profile and openings, 1 setup.
- Blade: SendCutSend, centre bore O21.
- Hub: turned, hardened.

Open: kv, blade thickness, drive cost, top-bridge tradeoff, thrust washer source, hardened shaft price.
