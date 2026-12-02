"""Erwin humanoid robot: every dimension in one place (millimetres).

Robot frame: +Z up, +X = the robot's LEFT, -Y = the robot's FRONT (the face looks toward -Y).
Overall targets from the owner's note: height 420, waist 160, arm 130, eye holes in the head.

FIT RULE (owner's request): every hole or pocket that holds a bought component is the
component's nominal size + CLEARANCE (0.5 mm total = 0.25 mm per side). Where community
measurements disagree, the nominal is the LARGEST measured value, so the part always fits.
Screw pilot holes are the one exception: they are deliberately smaller than the screw.
"""

CLEARANCE = 0.5
C2 = CLEARANCE / 2  # per side

# ---------------------------------------------------------------- fasteners
M3_CLEAR = 3.0 + CLEARANCE      # 3.5  bolt passes freely
M3_PILOT = 2.6                  # self-tapping M3 bites into the plastic
M3_NUT_AF = 5.5 + CLEARANCE     # 6.0  across flats, nut trap
M3_NUT_H = 2.4
M3_HEAD_D = 5.5 + CLEARANCE
M25_PILOT = 2.1                 # Raspberry Pi M2.5 self-tapping
M2_PILOT = 1.6                  # MG90S wing screws, camera, HC-SR04 clamp
M2_CLEAR = 2.0 + CLEARANCE

# ---------------------------------------------------------------- MG996R (6x: hips, knees, ankles)
# Sources (max taken): Core Electronics 40.7x19.7x42.9; GitHub models joeiddon/chess_robot,
# imageguy/projects, collinalexbell/chiron, xeonqq/openscad_designs, stustanet/ssn-openscad.
S6_L = 40.7            # body length (joeiddon 40.3, imageguy 40.3, stustanet 39.9, Core 40.7)
S6_W = 20.1            # body width (Core 19.7, joeiddon/imageguy 20.0, stustanet 20.1)
S6_H = 37.0            # bottom to case top incl. neck (imageguy 36.6, joeiddon 37.0)
S6_SHAFT_END = 10.2    # shaft centre to the near end face (stustanet 9.9, imageguy 10, joeiddon 10.5)
S6_EAR_Z = 26.6        # bottom of ears above case bottom (joeiddon 26, imageguy/stustanet 26.6)
S6_EAR_T = 2.5
S6_EAR_SPAN = 54.0     # tip to tip (joeiddon 53.3, collin 53.4, xeonqq 54)
S6_EAR_W = 20.0
S6_EAR_HOLE_PITCH = 48.8   # sources 47.9..49.9; MG996R ear holes are slotted, mid value hits all
S6_EAR_HOLE_Y = 10.0       # across the ear (all sources 9.9..10)
S6_SPLINE_TOP = 42.9       # case bottom to spline top (Core 42.9 total height)
S6_TURRET_D = 20.0         # round boss on the case top (imageguy 20)
S6_HORN_D = 25.0           # 25T aluminium disc horn, the horn this design expects
S6_HORN_FACE = 44.0        # case bottom to the horn's outer face when fitted (estimate)

# Cradle that holds an MG996R (servo frame: shaft on +z at x=y=0, case bottom at z=0,
# body along +x). The servo is pushed against the shaft-end wall, so the 0.5 mm length
# allowance sits at the far end and the shaft stays on the designed axis.
CR_WALL = 2.5          # side walls
CR_END = 8.0           # end walls (ears and their screws sit on them)
CR_FLOOR_GAP = 1.0     # air under the case: the ears, not the floor, locate the servo
CR_FLOOR = 5.0         # floor thickness (holds the idler-bolt nut)
CR_X0 = -S6_SHAFT_END                      # shaft-end inner wall
CR_X1 = S6_L - S6_SHAFT_END + CLEARANCE    # far inner wall (31.0)
CR_Y = S6_W / 2 + C2                       # inner half width (10.3)
CR_YO = CR_Y + CR_WALL                     # outer half width (12.8)
CR_XO0 = CR_X0 - CR_END                    # -18.2
CR_XO1 = CR_X1 + CR_END                    # 39.0
CR_ZB = -(CR_FLOOR_GAP + CR_FLOOR)         # floor underside (-6.0)
CR_CABLE_W = 9.0                           # cable slot in both end walls (cable side not assumed)
CR_CABLE_TOP = 8.0

# U-bracket around each MG996R (horn arm + idler arm are separate printed plates)
BR_RIN = 24.0          # base inner face, radius from the joint axis (cradle corner radius 22.25)
BR_ROUT = 31.0         # base outer face
BR_HALF = 13.0         # base half width (tangential)
ARM_T = 4.0            # arm plate thickness
ARM_GAP = 1.0          # air between idler arm and cradle floor
HORN_RECESS = 1.5      # disc horn sits this deep in the horn arm
HORN_ARM_R = 16.0      # horn arm round end radius (25.5 recess + walls)
IDLER_ARM_R = 10.0
HORN_ZI = S6_HORN_FACE - HORN_RECESS       # horn arm inner face (42.5)
HORN_ZO = HORN_ZI + ARM_T                  # 46.5
IDL_ZI = CR_ZB - ARM_GAP                   # idler arm inner face (-7.0)
IDL_ZO = IDL_ZI - ARM_T                    # -11.0
BR_CENTER = (HORN_ZO + IDL_ZO) / 2         # 17.75: mid-plane of the bracket on the shaft axis
SLEEVE_OD = 8.0
SLEEVE_HOLE = SLEEVE_OD + CLEARANCE        # 8.5 idler arm bearing hole
SLEEVE_LEN = ARM_GAP + ARM_T + CLEARANCE   # 5.5 (arm floats 0.5 mm axially)
CAP_D = 14.0
CAP_T = 2.0
KEY_W, KEY_D, KEY_H = 10.0, 3.0, 3.0       # alignment tongue arm -> base end face
ARM_SCREW_T = 8.0                          # arm screws at +-8 tangential, radius 27.5

# ---------------------------------------------------------------- MG90S (3x: neck, shoulders)
# Sources: fanff/coco (23.0x12.4x22.8, wing 16.0 up, holes 27.8), BrettRD/kinematics_scad
# (22.8x12.3x22.5, holes 27.8), HaraldBlab/movement-projects (23.6, wing 18.6 up).
S9_L = 23.0
S9_W = 12.4
S9_H = 22.8
S9_SHAFT_END = 6.0
S9_WING_Z = 17.3       # 16.0 vs 18.6 between sources: mounting is designed to accept both
S9_WING_T = 2.6
S9_WING_SPAN = 32.5
S9_HOLE_PITCH = 27.8
S9_TURRET_H = 4.6
S9_SPLINE_H = 3.2
S9_HORN_L = 34.5       # double-arm / cross horn, tip to tip
S9_HORN_W = 6.5
S9_HORN_RECESS = 2.0
S9_PLATE = 4.0         # plate the servo hangs through
S9_CUT_X0 = -S9_SHAFT_END                  # cut-out, shaft end flush
S9_CUT_X1 = S9_L - S9_SHAFT_END + CLEARANCE
S9_CUT_Y = S9_W / 2 + C2
S9_HOLE_X = (S9_L / 2 - S9_SHAFT_END - S9_HOLE_PITCH / 2, S9_L / 2 - S9_SHAFT_END + S9_HOLE_PITCH / 2)
# horn outer face above the wing seat, i.e. above the plate face the wings rest on
S9_HORN_ABOVE = S9_H - S9_WING_Z + S9_TURRET_H + S9_SPLINE_H + 0.5

# ---------------------------------------------------------------- other components
PI_L, PI_W, PI_T = 85.0, 56.0, 1.4          # Raspberry Pi 3 (NopSCADlib RPI3)
PI_HOLES = ((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5))
PI_STANDOFF = 5.0
PI_TALL = 17.0                               # USB stack above the PCB
CAM_W, CAM_H = 25.0, 24.0                    # OV5647 5 MP board (NopSCADlib rpi_camera_v1)
CAM_HOLE_DX, CAM_HOLE_DY = 21.0, 12.5        # lens sits on the line of the lower hole pair
CAM_LENS_UP = 9.6                            # lens centre above the board's lower edge
CAM_BLOCK = 8.0                              # square lens holder, 3 mm thick
CAM_BLOCK_T = 3.0
CAM_LENS_D = 7.5
SR_W, SR_H = 45.0, 20.0                      # HC-SR04 board
SR_CAN_D = 16.0                              # transducer can
SR_PITCH = 26.0                              # can spacing (clones vary; holes are slotted 0.8)
SR_SLOT = 0.8
SPK_D = 40.0                                 # 4 ohm 3 W speaker
CELL_D, CELL_L = 18.4, 70.7                  # 18650 (largest: protected LUMINTOP 70.7)
PACK_X = 4 * CELL_D + 1.0                    # 4S1P flat pack incl. wrap (74.6)
PACK_Y = CELL_L + 3.0                        # incl. nickel strips (73.7)
PACK_Z = CELL_D + 1.0                        # 19.4
ESTOP_D = 22.0                               # 22 mm panel-mount latching mushroom
BUTTON_D = 12.0                              # 12 mm panel push buttons
SWITCH_D = 12.0                              # main switch, 12 mm bushing toggle
JACK_D = 8.0                                 # 5.5x2.1 panel DC jack, M8 thread
LED_D = 5.0

# ---------------------------------------------------------------- body layout (robot frame)
HEIGHT = 420.0
WAIST = 160.0
ARM_LEN = 130.0

X_LEG = 46.25                      # leg mid-plane
SOLE_T = 5.0
Z_ANKLE = SOLE_T + BR_RIN          # 29   ankle roll axis
Z_KNEE = Z_ANKLE + CR_XO1 + BR_ROUT   # 99 knee pitch axis
Z_HIP = Z_KNEE + CR_XO1 + BR_ROUT     # 169 hip pitch axis
X_HIP0 = X_LEG - BR_CENTER         # hip servo frame origin x (shaft points outward)
X_KNEE0 = X_HIP0 + (IDL_ZI - CR_ZB)   # knee frame 1 mm inboard: thigh prints flat
Y_ANKLE0 = 7.0                     # ankle servo frame origin y (shaft points to the front)
X_ANKLE = X_KNEE0 + BR_CENTER      # ankle/foot mid-plane (X_LEG - 1)

HIPFL_T = 5.0                      # hip mount flange (cable groove on top)
Z_PELVIS0 = Z_HIP + CR_XO1 + HIPFL_T  # 213
PELVIS_T = 5.0
Z_PELVIS1 = Z_PELVIS0 + PELVIS_T   # 218
TORSO_X = WAIST / 2                # 80
TORSO_Y = 45.0
SHELL_T = 2.5
DECK_T = 3.0
Z_DECK_LO = 244.0                  # bottom face; battery + BMS below
Z_DECK_HI = 285.0
DECK_X, DECK_Y = 69.5, 40.0
ROD_X, ROD_Y = 64.0, 36.0          # 4x M3 threaded rods
BOSS_X, BOSS_Y = 72.0, 37.0              # shell screw bosses (M3 into pilots)
SHP_T = 5.0
Z_SHP1 = 328.0                     # shoulder plate top
Z_SHP0 = Z_SHP1 - SHP_T            # 323 = shell top
Z_SH = 309.0                       # shoulder pitch axis
SHB_X1 = TORSO_X - SHELL_T - CLEARANCE - S9_WING_T   # 74.4 outer face of shoulder bracket
SHB_X0 = SHB_X1 - S9_PLATE
ARM_XI = SHB_X1 + S9_HORN_ABOVE - S9_HORN_RECESS     # arm inner face (nominal)
ARM_TH = 14.0
ARM_TOP = Z_SH + 14.0

HEAD_W, HEAD_D = 90.0, 80.0
HEAD_Z0 = Z_SHP1 + S9_HORN_ABOVE - S9_HORN_RECESS    # head bottom face (nominal)
HEAD_H = HEIGHT - HEAD_Z0                            # top lands exactly on 420
HEAD_WALL = 2.5
HEAD_BOTTOM_T = 3.5
EYE_HOLE = 8.0                     # owner's note: holes for the eyes
EYE_SOCKET = 18.0
EYE_X = 16.0
Z_EYE = HEIGHT - 22.0
NECK_Y = 0.0
SPK_Z = HEAD_Z0 + 24.0

# joint ranges the parts must clear (software limits from config/defaults.json, gaits.json)
RANGE = {"hip": 60, "knee": 60, "ankle": 30, "head": 60, "arm": 80}

# printer: a common 220 x 220 x 250 bed
BED = (220.0, 220.0, 250.0)
