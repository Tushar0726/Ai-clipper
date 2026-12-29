# sheet.sh <topic> <lang> : contact sheet of every scene
cd "$(dirname "$0")"; rm -rf $1/sheet
for g in hook,myth,twist food,acid,erode tunnel,pain,clove kids,heal,end; do timeout 110 node render.cjs $1 $2 sheet $g & done; wait
cd $1/sheet; L="";n=0; for k in hook myth twist food acid erode tunnel pain clove kids heal end; do for i in 0 1 2; do L="$L -i $k$i.jpg"; n=$((n+1)); done; done
ffmpeg -y -loglevel error $L -filter_complex "$(for i in $(seq 0 $((n-1))); do printf "[$i]scale=216:-1[a$i];"; done)$(for i in $(seq 0 $((n-1))); do printf "[a$i]"; done)xstack=inputs=$n:fill=black:layout=$(for i in $(seq 0 $((n-1))); do printf "%s_%s|" $((i%9*216)) $((i/9*384)); done | sed 's/|$//')" ../sheet.png
