# sheet2.sh <topic> [scene list per process...] : contact sheet of stills
cd "$(dirname "$0")"; T=$1; shift; for g in "$@"; do timeout 100 node render2.cjs $T sheet $g & done; wait
L=""; n=0; for g in "$@"; do for k in ${g//,/ }; do for i in 0 1 2; do [ -f $T/sheet/$k$i.jpg ] && { L="$L -i $T/sheet/$k$i.jpg"; n=$((n+1)); }; done; done; done; C=${COLS:-9}
ffmpeg -y -loglevel error $L -filter_complex "$(for i in $(seq 0 $((n-1))); do printf "[$i]scale=216:384[a$i];"; done)$(for i in $(seq 0 $((n-1))); do printf "[a$i]"; done)xstack=inputs=$n:fill=black:layout=$(for i in $(seq 0 $((n-1))); do printf "%s_%s|" $((i%C*216)) $((i/C*384)); done | sed 's/|$//')" $T/sheet.png
