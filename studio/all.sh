#!/bin/sh
# Renders every scene in both lights into out/. Takes a few minutes on a CPU.
cd "$(dirname "$0")"
{ for m in night day; do echo "island $m 36"; echo "island $m 24 fire"; for s in stadium dumpling clarus hunch linnet foreshock shoal signalbox; do echo "$s $m 36"; done; done; } | xargs -P 4 -L 1 node render.js
