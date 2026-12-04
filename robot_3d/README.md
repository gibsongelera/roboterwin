# Erwin robot: 3D-printable body

A 420 mm humanoid body for the Erwin robot (Raspberry Pi 3, 6 × MG996R in the legs,
3 × MG90S for the head and shoulders, 4 × SG90 for the elbows and hands), sized from the owner's note:

| Owner's note | Model |
| --- | --- |
| Height 42 cm | 420.0 mm, foot sole to head top (asserted in `src/assembly.py`) |
| Waist 16 cm | 160 mm pelvis / torso width |
| Arms 13 cm | 130.0 mm from shoulder top to fingertips (measured by `checks/arm_sweep.py`) |
| Working hands, 2 SG90 each | Each arm lifts, bends at the elbow, and opens and closes its hand |
| *Sa ulo dapat may butas para sa mata* | Two Ø8 mm eye holes in 18 mm eye sockets; the camera looks out of the left one |
| 0.5 mm allowance | Every pocket or hole for a bought part is its nominal size + 0.5 mm (0.25 mm per side), measured by `checks/fit_clearance.py` |

![front](renders/front.png)
![arms reaching](renders/arms_reach.png)

**Already printed an earlier version?** Only the arm changed. Files 01–20 are the same as before; the old
`21_arm` is replaced by files 21–26.

## Files

| Folder | What |
| --- | --- |
| `stl/` | 27 print-ready STLs, already turned to their print orientation, file name = `NN_part_xQUANTITY.stl` |
| `step/` | The same parts as STEP (for editing in other CAD), plus `erwin_robot_assembly.step` |
| `renders/` | Pictures, and `erwin_robot_assembly.glb` (open in any 3D viewer) |
| `src/` | The parametric model (build123d). `src/spec.py` holds every dimension and where it came from |
| `checks/` | The checks below |

## Print these first: the fit tests

Print `01_fit_test_servo`, `02_fit_test_panel` and `27_fit_test_arm` before anything else. They are cut by the
**same code** as the robot parts, so if your parts fit them, they fit the robot.

- **MG996R** drops into the cradle by hand, with a hair of play. The cable leaves through an end-wall window.
- **25 mm aluminium disc horn** sits flat in its recess.
- **MG90S** passes through the cut-out, and its wings rest on the plate.
- **MG90S cross horn** sits in its cross recess.
- A printed `10_idler_sleeve` turns freely in the Ø8.5 hole.
- **SG90** drops into the pocket of `27_fit_test_arm`, its double and single horns fit the two tapered slots, and the pin of a printed `24_elbow_cap` turns freely in the hole.
- **Panel parts** go through their holes on the fit-test panel. That covers the E-stop, buttons, switch, DC jack and LEDs, the HC-SR04 cans, the camera posts and the speaker ring.

If everything is tight, your printer over-extrudes or has elephant foot. Calibrate the printer
first. Only then, if needed, change `CLEARANCE` in `src/spec.py` and re-export (see
[Changing a size](#changing-a-size)).

## Print list

Material **PETG**, not PLA. The servos warm up, so do the buck converters and the MQ-2 heater, and PLA creeps under screws.
Recommended: 0.4 mm nozzle, 0.2 mm layers, 4 walls, 30–40 % gyroid infill for the legs,
pelvis and shoulder plate, 20 % for the shells and head. Keep horizontal expansion at 0, because the
allowance is already in the model. Every part fits a 220 × 220 × 250 mm bed.

**No supports are needed:** every part passed the printability check with no overhang below 45°.

| # | Part | Qty | Printed | Notes |
| --- | --- | --- | --- | --- |
| 01 | fit_test_servo | 1 | floor down | print first |
| 02 | fit_test_panel | 1 | flat | print first |
| 03 | hip_mount | 2 | cradle floor down | bolts under the pelvis |
| 04 | thigh | 2 | as is | hip U-bracket base + knee servo cradle |
| 05 | shin | 2 | as is | knee U-bracket base + ankle servo cradle |
| 06 | foot | 2 | sole down | ankle horn arm is part of the foot |
| 07 | foot_idler | 2 | plate flat | bolts onto the foot |
| 08 | horn_arm_mg996r | 4 | outer face down | hips and knees |
| 09 | idler_arm_mg996r | 4 | flat | hips and knees |
| 10 | idler_sleeve | 6 | flat | one per leg joint |
| 11 | idler_cap | 6 | flat | one per leg joint |
| 12 | pelvis | 1 | flat | battery tray on top |
| 13 | deck_lower | 1 | flat | electronics deck |
| 14 | deck_upper | 1 | flat | Raspberry Pi deck |
| 15 | torso_front | 1 | face down | HC-SR04 "eyes" on the chest, 6 status LEDs |
| 16 | torso_back | 1 | back face down | E-stop, 3 buttons, switch, DC jack |
| 17 | shoulder_plate | 1 | flat | neck servo |
| 18 | shoulder_bracket | 2 | on its side | shoulder servos |
| 19 | head_shell | 1 | face down | eyes, camera posts, mouth grille / speaker |
| 20 | head_back | 1 | back face down | head lid |
| 21 | upper_arm | 2 | outer face down | shoulder end + elbow SG90 |
| 22 | forearm_left | 1 | back down | gripper SG90, palm and fixed finger |
| 23 | forearm_right | 1 | back down | mirrored |
| 24 | elbow_cap | 2 | flat, pin up | outer side of the elbow |
| 25 | jaw_left | 1 | front down | moving finger |
| 26 | jaw_right | 1 | front down | mirrored |
| 27 | fit_test_arm | 1 | flat | print first |

**One STL per side.** Each leg part is symmetric about its servo's mid-plane, apart from a cable
window. Print the same file twice and build the right leg as the mirror image of the left.
On the right leg, the knee and ankle cable windows end up on the other side, which does not
matter. The right shoulder bracket, upper arm and elbow cap are the left ones turned around. Only the
forearm and the jaw have a left and a right file (left = the **robot's** left).

About 860 cm³ of solid plastic. At 4 walls and 30 % infill that is roughly 650–700 g of PETG.
With the servos, Pi and battery the robot comes to about 1.4–1.6 kg (estimate). Lighter walks better, so keep the arms and head at low infill.

## What else to buy (fasteners)

| Qty | Item | Where |
| --- | --- | --- |
| 24 | M3 × 12 self-tapping (or machine) screws | MG996R ears into the cradles (2.6 mm pilots) |
| 16 | M3 × 16 self-tapping screws | bracket arms into the U-bracket bases |
| 6 | M3 × 12 bolts + 6 M3 nuts | leg joint idlers: cap → sleeve → cradle floor, nut trapped under the servo |
| 8 | M3 × 10 bolts + 8 M3 nuts | hip mounts to the pelvis (nuts in the pelvis top) |
| 4 | M3 × 10 bolts + 4 M3 nuts | foot idlers to the soles (nuts from below) |
| 4 | M3 threaded rod, about 125 mm + 24 M3 nuts | torso spine: pelvis → decks → shoulder plate |
| 8 | M3 × 12 self-tapping screws | torso shell corner bosses (from the pelvis and shoulder plate) |
| 4 | M3 × 12 bolts + 4 M3 nuts | shoulder brackets to the shoulder plate |
| 4 | M3 × 12 self-tapping screws | elbow caps to the forearms |
| 4 | M3 × 8 screws | head lid |
| 4 | M2.5 × 6 self-tapping | Raspberry Pi on the deck standoffs |
| 4 | M2 × 6 self-tapping | camera board on its posts |
| 2 + 2 | M2 × 6 + 7 mm washers | speaker clamp |
| 2 + 2 | M2 × 6 + washers | HC-SR04 clamp |
| — | screws supplied with the servos | MG90S and SG90 wings, all horns |
| 4 | servo extension leads, 15–30 cm | elbow and hand cables into the body |
| 1 strip | thin rubber or foam tape, 1 mm (optional) | on the grip pads, holds smooth things better |
| 1 | 20 mm hook-and-loop strap | battery |
| 6 + 3 | 25T Ø25 aluminium disc horns (MG996R) / cross horns (MG90S) | joints |
| 2 + 2 | double-arm / single-arm horns from the SG90 packs | elbows / jaws |

## Assembly order

1. **Centre every servo at 90°** before fitting any horn, using the robot software or a servo tester at 1500 µs. The model's home pose is every servo at 90°.
2. **Leg joint (hip, knee):**
   1. Push a nut into the hex trap in the cradle floor.
   2. Seat the MG996R, pushing it toward the shaft-end wall; the 0.5 mm allowance is at the far end. Screw in the 4 ears.
   3. Screw the disc horn onto the spline. Lay the horn arm over it and drill the horn's screw holes through the arm, using the horn as the template. Fix the horn with screws.
   4. On the other side, fit sleeve → idler arm → cap and screw an M3 × 12 through them into the trapped nut.
   5. Screw both arms to the next part's U-bracket base, 2 × M3 × 16 each. The key tongue locates each arm.
3. **Ankle:** the foot's own horn arm takes the ankle horn. The foot idler rides on the sleeve and bolts to the sole.
4. **Torso, from the bottom up:**
   1. Pelvis with the hip mounts bolted underneath.
   2. The 4 threaded rods with the lower deck, then the upper deck with the Pi.
   3. The front and back shells, closed by the shoulder plate.
   4. Tighten the rod nuts last.
5. **Head:** the neck MG90S hangs through the shoulder plate, and its horn fits the recess under the head. Fit the camera on the 4 posts behind the left eye and the speaker in the ring behind the mouth, then close the lid.
6. **Arms.** Do each arm on the table, then fit it to the robot:
   1. Fix the MG90S cross horn in the shoulder end of the upper arm with two of the small servo screws.
   2. Elbow: feed the SG90 plug out of the side window at the **back** of the arm, press the servo in and
      screw down its 2 wings.
   3. Fix a double-arm horn in the slot of the forearm plate (2 small screws and a drop of superglue).
      With the servo at 90° and the forearm straight, push it onto the elbow shaft and fit the centre
      screw through the hole in the plate.
   4. Put the elbow cap on the outer side: pin into the upper arm, then 2 × M3 × 12 into the forearm.
      The elbow must swing freely by hand.
   5. Hand: feed the SG90 plug out of the back of the forearm, press the servo in from the front and
      screw down its wings. Fix a **single-arm** horn in the jaw (or cut a double one in half).
   6. With the hand servo at 90°, push the jaw on **half open**, fingertips about 16 mm apart, and fit the
      centre screw.
   7. With the shoulder servo at 90°, push the arm onto it hanging straight down. The screw goes in from
      outside, through the hole in the shoulder.
7. **Cables:** the two arm cables run up the back of the arm and enter the body through a side vent. Leave a
   40 mm loop behind the elbow and another at the shoulder, and tie them to the upper arm with one cable tie.
   Leg cables leave each cradle through its end-wall or side window and reach the torso through the slots by the hips. The camera ribbon goes down through the slot beside the neck.

## Joint travel (checked)

| Joint | Travel from home | Servo |
| --- | --- | --- |
| Hip pitch | ±60° | MG996R |
| Knee pitch | ±60° | MG996R |
| Ankle roll | ±30° | MG996R |
| Head yaw | ±60° | MG90S |
| Shoulder (lift) | ±80° | MG90S |
| Elbow (bend) | −20° to +85° (forward) | SG90 |
| Hand | jaw 0° (closed) to 60°; 25° = half open at servo 90° | SG90 |

## What the hands can do

| | |
| --- | --- |
| Object size | 2 to 30 mm between the fingertips. A round object up to 35 mm fits if it enters from the front or back. |
| Weight | about 50 g at full reach. Estimated from the arm's weight, using half of the servos' stall torque (1.8 kg·cm MG90S, 1.2 kg·cm for a weak SG90 clone) |
| Reach | about 115 mm from the shoulder, straight ahead. The hands pass beside the body, so they cannot meet in front of it |
| Height | Fingertips hang 195 mm above the ground, so the robot picks from a **table, shelf or someone's hand, not from the floor** |

Hold **Close** on the phone until the hand grips, then let go. A small servo that keeps pushing against an
object gets hot and can burn out, so do not leave it squeezing hard for minutes.

## Checks (all pass)

Run from `robot_3d/` with the [text-to-cad](https://github.com/earthtojake/text-to-cad) `cad` tool. The fit, collision, arm and STL checks each include a fault planted on purpose, and catch it.

| Check | What it proves | Command |
| --- | --- | --- |
| Fit allowance | 52 fits (servo pockets, horn recesses, idler holes, key slots, MG90S cut-outs, battery tray, speaker ring, every panel hole, rod holes) are nominal + 0.50 mm, ±0.02 | `cad run checks/fit_clearance.py` |
| Collisions | No two parts, servos or components overlap at home, at the four limit-pose combinations, and at 1/3 and 2/3 of the way to each | `cad model interference <id>` on `src/assembly.py` and `checks/pose_sweep.py` models |
| Arm | Elbow and jaw swept in 5° steps without touching; 130.0 mm long; grips round objects from 2 to 35 mm; payload estimate; parts printed twice really fit both sides | `cad run checks/arm_sweep.py` |
| Printability | FDM, PETG, 220 × 220 × 250 bed: all 27 parts OK | `bash checks/dfm_all.sh` |
| STL files | Watertight, normals out, on the bed, fit the bed | `cad run checks/stl_check.py` |

**What the checks do not cover:**

- Collisions are checked at the poses listed, not along every path between them.
- The fit check measures the model, not your printer.
- Strength under load was not simulated, and the grip and payload figures are calculated, not tested on a real arm.
- Cables are not in the model.
- The head shell keeps 5 harmless warnings: two 10 mm bridges at the eye-socket ledge and three flat 2 mm ceilings in the neck horn pocket.

## Measure your parts

Clone parts vary. Before printing everything, check that yours are not bigger than these. Each value is the largest of several published measurements; sources are in `src/spec.py`.

| Part | Nominal used |
| --- | --- |
| MG996R body | 40.7 × 20.1 mm, ear hole pitch 47.9–49.9 (pilots at 48.8, ears are slotted) |
| MG996R disc horn | Ø25 mm, 25T |
| MG90S body | 23.0 × 12.4 mm, wing seat 16.0–18.6 mm above the bottom (both fit) |
| MG90S cross horn | 34.5 × 6.5 mm |
| SG90 body | 23.0 × 12.6 mm, wing seat 15.4–16.0 mm above the bottom |
| SG90 horns | hub Ø7.3, arm 4.5 mm wide at the tip, double arm 35.5 mm tip to tip |
| HC-SR04 | Ø16 cans at 26 mm pitch (holes slotted ±0.4 for clones) |
| E-stop / buttons / switch / DC jack / LEDs | Ø22 / Ø12 / Ø12 / M8 / Ø5 mounting |
| Speaker | Ø40 mm |
| 4S1P 18650 flat pack | 74.6 × 73.7 × 19.4 mm |
| Camera board (OV5647) | 25 × 24 mm, holes 21 × 12.5 mm |
| Raspberry Pi 3 | 85 × 56 mm, standard hole pattern |

## Changing a size

Every dimension is in `src/spec.py`. Change it there, then rebuild and re-check:

```
cad run src/exports.py
cad run checks/fit_clearance.py
cad run checks/stl_check.py
bash checks/dfm_all.sh
```

## Sources

- MG996R: [Cornell ECE MG996R datasheet](https://people.ece.cornell.edu/land/courses/ece4760/FinalProjects/f2017/kmv48_rp625/kmv48_rp625/kmv48_rp625/MG996RTowerPro.pdf), [Core Electronics](https://core-electronics.com.au/mg996r-metal-gear-servo-11-kg-cm.html), and the models in [joeiddon/chess_robot](https://github.com/joeiddon/chess_robot), [imageguy/projects](https://github.com/imageguy/projects), [collinalexbell/chiron](https://github.com/collinalexbell/chiron), [xeonqq/openscad_designs](https://github.com/xeonqq/openscad_designs), [stustanet/ssn-openscad](https://github.com/stustanet/ssn-openscad)
- MG90S: [fanff/coco](https://github.com/fanff/coco), [BrettRD/kinematics_scad](https://github.com/BrettRD/kinematics_scad), [HaraldBlab/movement-projects](https://github.com/HaraldBlab/movement-projects)
- SG90: [kartchnb/openscad-servo-library](https://github.com/kartchnb/openscad-servo-library) (measured clone), [yoshinari-nomura/coaji](https://github.com/yoshinari-nomura/coaji), [phooky/gen5plotter](https://github.com/phooky/gen5plotter), [robotalks/zupi](https://github.com/robotalks/zupi), [TimPhillip/3d-printing](https://github.com/TimPhillip/3d-printing), [ledalert/cadmodel-sg90](https://github.com/ledalert/cadmodel-sg90), [lhartmann/HCAD](https://github.com/lhartmann/HCAD), [diydan/hauntology](https://github.com/diydan/hauntology); torque from the [University of Hamburg copy of the datasheet](https://tams.informatik.uni-hamburg.de/lehre/2023ss/vorlesung/es/doc/sg90.pdf)
- Raspberry Pi, HC-SR04, camera, 18650: [nophead/NopSCADlib](https://github.com/nophead/NopSCADlib)
- CAD tool and the agent skills in `.claude/skills/cad` and `.claude/skills/print3d`: [earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad)
