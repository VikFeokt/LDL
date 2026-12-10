#!/bin/bash
set -e

# Ensure AMBER / Conda binaries are in PATH inside subshells
if [ -n "$AMBERHOME" ] && [ -f "$AMBERHOME/amber.sh" ]; then
  source "$AMBERHOME/amber.sh"
elif [ -n "$CONDA_PREFIX" ]; then
  export PATH="$CONDA_PREFIX/bin:$PATH"
fi

for dir in lacnac_md sia26_md; do
  echo "=========================================="
  echo "Starting 1 ns MD pipeline for $dir"
  echo "=========================================="
  cd /media/benq/ADATA/asgr1/new/MD/$dir

  # 1. Energy Minimization
  cat << 'EOM' > min.in
Minimization
&cntrl
  imin=1, maxcyc=50000, ncyc=25000,
  cut=10.0, ntb=1,
  ntr=1, restraintmask='@CA,C,N,O | :CA | :134', restraint_wt=5.0,
/
EOM

  # 2. Heating (0 K -> 300 K, 100 ps)
  cat << 'EOM' > heat.in
Heating to 300 K
&cntrl
  imin=0, irest=0, ntx=1,
  nstlim=50000, dt=0.002,
  ntc=2, ntf=2,
  cut=10.0, ntb=1,
  ntt=3, gamma_ln=2.0, tempi=0.0, temp0=300.0, ig=-1,
  ntr=1, restraintmask='@CA,C,N,O | :CA | :134', restraint_wt=5.0,
  ioutfm=1,
  ntpr=1000, ntwx=5000, ntwr=5000,
/
EOM

  # 3. NPT Equilibration (200 ps)
  cat << 'EOM' > equil.in
NPT Equilibration
&cntrl
  imin=0, irest=1, ntx=5,
  nstlim=100000, dt=0.002,
  ntc=2, ntf=2,
  cut=10.0, ntb=2, ntp=1, taup=2.0,
  ntt=3, gamma_ln=2.0, temp0=300.0, ig=-1,
  ntr=1, restraintmask='@CA,C,N,O | :CA | :134', restraint_wt=5.0,
  ioutfm=1,
  ntpr=2500, ntwx=5000, ntwr=5000,
/
EOM

  # 4. 1 ns Production MD (500,000 steps @ 2 fs -> 1000 frames)
  cat << 'EOM' > prod.in
1 ns Production MD
&cntrl
  imin=0, irest=1, ntx=5,
  nstlim=500000, dt=0.002,
  ntc=2, ntf=2,
  cut=10.0, ntb=2, ntp=1, taup=2.0,
  ntt=3, gamma_ln=2.0, temp0=300.0, ig=-1,
  ntr=1, restraintmask='@CA,C,N,O | :CA | :134', restraint_wt=5.0,
  ioutfm=1,  
  ntpr=1000, ntwx=1000, ntwr=10000,
/
EOM

  # 5. MM/GBSA + MM/PBSA
  cat << 'EOM' > mmpbsa_ent.in
&general
   endframe=50, verbose=1,
#  entropy=1,
/
&gb
  igb=2, saltcon=0.100
/
EOM

  # 1. Minimization on pmemd.cuda (skip if already finished)
  if [ ! -f min.rst ]; then
    echo "Running Minimization on pmemd.cuda..."
    pmemd.cuda -O -i min.in -o min.out -p comp_solv.prmtop -c comp_solv.inpcrd -r min.rst -ref comp_solv.inpcrd
  else
    echo "Found existing min.rst, skipping Minimization."
  fi

  # 2. Heating on pmemd.cuda (skip if already finished)
  if [ ! -f heat.rst ]; then
    echo "Running Heating on pmemd.cuda..."
    pmemd.cuda -O -i heat.in -o heat.out -p comp_solv.prmtop -c min.rst -r heat.rst -x heat.netcdf -ref min.rst
  else
    echo "Found existing heat.rst, skipping Heating."
  fi

  # 3. NPT Equilibration on sander.MPI (skip if already finished)
  if [ ! -f equil.rst ]; then
    echo "Running NPT Equilibration on pmemd.cuda..."
    pmemd.cuda -O -i equil.in -o equil.out -p comp_solv.prmtop -c heat.rst -r equil.rst -x equil.netcdf -ref min.rst
  else
    echo "Found existing equil.rst, skipping Equilibration."
  fi

  # 4. 1 ns Production on pmemd.cuda
  echo "Running 1 ns Production MD on pmemd.cuda..."
  pmemd.cuda -O -i prod.in -o prod.out -p comp_solv.prmtop -c equil.rst -r prod.rst -x prod.netcdf -ref equil.rst

  # 5. MM/GBSA
  echo "Running MM/GBSA..."
  MMPBSA.py -O -i mmpbsa_ent.in \
    -o FINAL_RESULTS_ENTROPY.dat \
    -sp comp_solv.prmtop -cp comp.prmtop -rp prot.prmtop -lp lig.prmtop \
    -y prod.netcdf
done

echo "All simulations and MM/GBSA calculations completed successfully!"

