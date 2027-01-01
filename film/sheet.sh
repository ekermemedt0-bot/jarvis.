#!/bin/bash
# contact sheet preview: sheet.sh OUTDIR "t,t,.." cols [w h spp]
D=$1; T=$2; C=${3:-4}; W=${4:-270}; HH=${5:-480}; S=${6:-4}; rm -rf $D; mkdir -p $D
IFS=, read -ra X <<< "$T"; n=${#X[@]}; h=$(((n+1)/2)); a=$(IFS=,; echo "${X[*]:0:h}"); b=$(IFS=,; echo "${X[*]:h}")
for q in "$a" "$b"; do [ -n "$q" ] && (python film.py $D/r --times $q --res $W $HH --spp $S --threads 2 >$D/log$RANDOM 2>&1 && python comp.py $D/r $D/c --times $q --size $((W*2)) $((HH*2)) 2>&1|tail -3) & done; wait
grep -hE "Error|^  File" $D/log* | head; python - $D $C <<'P'
import sys,glob,cv2,numpy as np
f=sorted(glob.glob(sys.argv[1]+'/c/*.jpg')); c=int(sys.argv[2]); I=[cv2.imread(x) for x in f]
for i,x in zip(I,f): cv2.putText(i,f"{int(x[-9:-4])/24:.2f}",(8,24),0,.7,(0,255,255),2)
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(sys.argv[1]+'/sheet.jpg',np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,88])
P
