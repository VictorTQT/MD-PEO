#!/bin/bash
module load gromacs/2019.4
module load mpi/openmpi/4.0.2
module load cmake/3.18.1
module load library/fftw/3.3.8mpi
module load library/lapack/3.8.0openmpi402
module load gcc/6.3.0
module load library/lapack/3.8.0openmpi402
module load gcc/6.3.0

echo "Polystat data"    

START=71
END=100

for ((i=START; i<=END; i++)); do
gmx polystat -s 70ns_100_no_shear.tpr -f 70ns_100_no_shear_noPBC.xtc -n 100-index.ndx -o "70ns_100_no_shear_ETHOX${i}.xvg" << EOF
$((i + 3))
EOF
echo "Generated: polystat_ETHOX${i}.xvg"
done

