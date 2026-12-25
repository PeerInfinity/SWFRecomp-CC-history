#!/bin/bash
# fixreadme.sh <land dir>: both sides only added rows to regression/README.md: keep both
f=$1/m.ruffle-tests_tests_swfs_regression_README.md
sed -i '/^<<<<<<< /d;/^=======$/d;/^>>>>>>> /d' $f; grep -v regression/README.md $1/conflicts > $1/c2; mv $1/c2 $1/conflicts
