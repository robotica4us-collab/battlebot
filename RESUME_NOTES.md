# battlebot - state at 2026-12-13 (America/Chicago)
Model: CadQuery, run with /home/box/.venvs/cnc-agent-pro/bin/python beetle.py (outputs to out_files/; BATTLE_OUT overrides). Guard default 0.040 in Ti (SendCutSend flats, bent in-house).
Done 2026-12-13 (TCS Smart Setup fix): no chamfers; arms are plain rectangles; guard bosses/inserts removed (M3 through-bolts + nyloc nuts in hex traps + 3.5 mm loose spacers); lid insert bores drilled with a cone tip; R_MIN 3.2; relief O6.35.
Smart Setup: plan clears (no PLAN_PROFILE_OVERHANG). Post refuses PLAN_ACCESS_UNSUPPORTED for side-access setups (TCS limitation, see README 'TCS Smart Setup fix'). Diagnostics in tcs_diag/.
Env switches kept for diagnosis only: SS_NOSHAFT, SS_NOGH, SS_NOPX, SS_ARMVAR (slope|none|rect), SS_BORE, SS_CONE.
Open: JLCMC part numbers for guard screws/nuts/washers not picked; nut seat angle; TCS side-setup support.
