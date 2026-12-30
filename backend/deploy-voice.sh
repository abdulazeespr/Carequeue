#!/bin/sh
# Deploys the voice worker to LiveKit Cloud. See docs/DEPLOY.md.
#   ./deploy-voice.sh create --region ap-south --secrets-file .env.voice   (first time)
#   ./deploy-voice.sh deploy                                               (after changes)
# `lk` needs a file named Dockerfile, so it is given a folder of its own. It keeps
# livekit.toml, the id of the deployed agent, in that folder: do not delete it.
set -eu
command=${1:?usage: deploy-voice.sh create|deploy [lk options]}
shift
here=$(cd "$(dirname "$0")" && pwd)
build=$here/.voice-build

# A path given to --secrets-file is relative to where the script was started.
mkdir -p "$build"
rm -rf "$build/app"
cp -r "$here/app" "$build/app"
cp "$here/requirements.txt" "$here/requirements-voice.txt" "$build/"
cp "$here/Dockerfile.voice" "$build/Dockerfile"
printf '**/__pycache__\n.env*\n' > "$build/.dockerignore"

exec lk agent "$command" "$build" "$@"
