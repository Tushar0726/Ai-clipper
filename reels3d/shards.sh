# shards.sh <topic> <n> [fps] : render all frames with n browsers; resumable
cd "$(dirname "$0")"; for k in $(seq 0 $(($2-1))); do node render2.cjs $1 $k $2 ${3:-60} > s$k.log 2>&1 & done; wait
