#!/bin/bash
module load gromacs/2019.4
module load mpi/openmpi/4.0.2
module load cmake/3.18.1
module load library/fftw/3.3.8mpi
module load library/lapack/3.8.0openmpi402
module load gcc/6.3.0
module load library/lapack/3.8.0openmpi402
module load gcc/6.3.0

echo "Generate index file" 
read -p "How many polymer molecules in the system? " num         

START=1
END=$num
CHUNK=355

# Run make_ndx with dynamic commands using here-document
gmx make_ndx -f 70ns_100_no_shear.tpr -o $num-index.ndx << EOF
$(for ((i=START; i<=END; i+=1)); do
  j=$((i + CHUNK - 1))
  echo "a $i-$j"
  echo "name $((i + 3)) ETHOX${i}"
done)
q
EOF

