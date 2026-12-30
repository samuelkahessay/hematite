#!/bin/bash
# Builds and signs the Mac app: mac/build.sh OUT_FOLDER
#
# SIGN names the certificate, as `security find-identity -v -p codesigning` lists it. Without it,
# the first valid certificate is used, and "-" when there is none: an app that runs on this Mac only.
set -euo pipefail
out=${1:?usage: mac/build.sh OUT_FOLDER}
here=$(cd "$(dirname "$0")/.." && pwd)
name=vein
id=local.vein
version=$(sed -n 's/^ *version: "\(.*\)"$/\1/p' "$here/package.blood")
sign=${SIGN:-$(security find-identity -v -p codesigning | sed -n '1s/.*) \([0-9A-F]\{40\}\) .*/\1/p')}

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
app="$work/$name.app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
(cd "$here" && blood build vein.main -o "$app/Contents/MacOS/$name" --release)

plist="$app/Contents/Info.plist"
cp "$here/mac/Info.plist" "$plist"
if [ -d "$here/mac/$name.icon" ]; then
    xcrun actool "$here/mac/$name.icon" --compile "$app/Contents/Resources" --app-icon "$name" \
        --output-partial-info-plist "$work/icon.plist" --platform macosx --target-device mac \
        --minimum-deployment-target 15.0 --errors --warnings --output-format human-readable-text
    /usr/libexec/PlistBuddy -c "Merge $work/icon.plist" "$plist"
fi
set_key() { plutil -replace "$1" -string "$2" "$plist"; }
set_key CFBundleExecutable "$name"
set_key CFBundleIdentifier "$id"
set_key CFBundleName "$name"
set_key CFBundleDisplayName "$name"
set_key CFBundleShortVersionString "$version"
set_key CFBundleVersion "$version"

codesign --force --options runtime --timestamp=none --sign "${sign:--}" "$app"
codesign --verify --strict --deep "$app"
mkdir -p "$out"
rm -rf "$out/$name.app"
ditto "$app" "$out/$name.app"
echo "$out/$name.app"
