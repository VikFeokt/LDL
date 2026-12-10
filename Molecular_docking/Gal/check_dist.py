cmd.load("5jq1.pdb", "crystal")
cmd.load("ggm.focused.pdbqt", "ggm")
cmd.load("sia23.focused.pdbqt", "sia23")
cmd.load("sia26.focused.pdbqt", "sia26")
cmd.select("ca", "(crystal and resn CA and chain A) within 4.0 of (crystal and resn ZPF and chain A)")

for lig in ["ggm", "sia23", "sia26"]:
    print(f"=== {lig.upper()} ===")
    n_states = cmd.count_states(lig)
    for s in range(1, n_states + 1):
        d3 = cmd.get_distance("ca", f"{lig} and resn GAL and name O3", state=s)
        d4 = cmd.get_distance("ca", f"{lig} and resn GAL and name O4", state=s)
        print(f"Mode {s:2d}: O3-Ca = {d3:5.2f} A | O4-Ca = {d4:5.2f} A")
