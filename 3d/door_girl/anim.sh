# anim.sh OUT W H SPP STEP PHASE shots...
o=$1;w=$2;h=$3;s=$4;st=$5;ph=$6;shift 6
declare -A M=([city]=city [dark]=city [lake]=lake [splash]=lake [bolt]=home [fridge]=home [lift]=home [vault]=home [plaza]=plaza [laugh]=plaza [store]=store [face]=store [gate]=gate [eyes]=gate)
for k in "$@"; do SHOT=$k ../b3d/v/bin/python s_${M[$k]}.py $o $w $h $s $ph 0 $st > log_$k.txt 2>&1; grep -hE "^scene|Error" log_$k.txt | grep -v CUEW; done
