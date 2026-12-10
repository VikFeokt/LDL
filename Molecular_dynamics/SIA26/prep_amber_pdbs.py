def clean_receptor(in_pdbqt, out_pdb):
    with open(in_pdbqt) as f, open(out_pdb, "w") as out:
        for line in f:
            if line.startswith("ATOM"):
                # Keep standard PDB columns 1-54, strip PDBQT charges/types
                out.write(line[:54] + "\n")
            elif line.startswith("HETATM") and "CA" in line[17:20]:
                out.write("TER\n")
                out.write(line[:54] + "  1.00 25.00          CA\n")
        out.write("TER\n")

def mol2_to_glycam_pdb(mol2_file, out_pdb, res_map):
    with open(mol2_file) as f, open(out_pdb, "w") as out:
        in_atoms = False
        idx = 1
        for line in f:
            if line.startswith("@<TRIPOS>ATOM"):
                in_atoms = True
                continue
            elif line.startswith("@<TRIPOS>"):
                in_atoms = False
            if in_atoms and line.strip():
                parts = line.split()
                aname = parts[1]
                x, y, z = float(parts[2]), float(parts[3]), float(parts[4])
                res_id = int(parts[6])
                # Skip polar H from PDBQT so GLYCAM06 adds all H cleanly with proper names
                if aname.startswith("H"):
                    continue
                g_res = res_map[res_id]
                elem = aname[0]
                out.write(f"HETATM{idx:5d}  {aname:<3s} {g_res:3s} L {res_id:3d}    {x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00           {elem}\n")
                idx += 1
        out.write("TER\n")

clean_receptor("receptor.ca12.pdbqt", "asgr1_amber.pdb")
mol2_to_glycam_pdb("lacnac.vinardo.mol2", "lacnac_glycam.pdb", {1: "4YB", 2: "0LB"})
mol2_to_glycam_pdb("sia26.vinardo.mol2", "sia26_glycam.pdb", {1: "6LB", 3: "0SA"})

for lig in ["lacnac", "sia26"]:
    with open("asgr1_amber.pdb") as r, open(f"{lig}_glycam.pdb") as l, open(f"complex_{lig}.pdb", "w") as out:
        out.write(r.read())
        out.write(l.read())
        out.write("END\n")
print("Created complex_lacnac.pdb and complex_sia26.pdb cleanly!")
