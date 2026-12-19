#!/bin/bash
# Videos über den Wegwerf-Zweig "media-tmp" bereitstellen (wird jedes Mal überschrieben, damit das Archiv nicht wächst).
# Nutzung: tools/push_media.sh media/a.mp4 media/b.mp4 ...  -> druckt den SHA für https://raw.githubusercontent.com/gzimademi3-max/channel-media/<SHA>/media/<datei>
set -e; cd "$(dirname "$0")/.."; export GIT_INDEX_FILE=$(mktemp -u)
git read-tree --empty; git add -f "$@"; T=$(git write-tree); S=$(git commit-tree $T -m "media $(date -u +%F)"); rm -f "$GIT_INDEX_FILE"; unset GIT_INDEX_FILE
git push -q -f origin $S:refs/heads/media-tmp; echo "$S"
