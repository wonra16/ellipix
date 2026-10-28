#!/usr/bin/env bash
# Sign the Linux packages with the owner's key (anahtar-olustur.sh): SHA256SUMS + SHA256SUMS.asc, and a detached
# <package>.sig per package. gpg asks for the passphrase itself; this script never sees it.
#
#   bash packaging/desktop/linux/imzala.sh <folder with .AppImage/.deb/.rpm> [key fingerprint or uid]
#
# Users verify with:  gpg --import ellipix-paket.pub.asc && gpg --verify SHA256SUMS.asc SHA256SUMS && sha256sum -c SHA256SUMS
set -euo pipefail
dir="${1:?usage: imzala.sh <folder> [key]}"
key="${2:-}"
cd "$dir"
shopt -s nullglob
pkgs=( *.AppImage *.deb *.rpm )
[ ${#pkgs[@]} -gt 0 ] || { echo "no packages in $dir" >&2; exit 1; }
sha256sum "${pkgs[@]}" > SHA256SUMS
opts=( --batch --yes --armor )
[ -n "$key" ] && opts+=( --local-user "$key" )
# --batch with no passphrase option: gpg-agent's pinentry still asks, the passphrase never touches this shell
gpg "${opts[@]}" --pinentry-mode ask --detach-sign --output SHA256SUMS.asc SHA256SUMS
for p in "${pkgs[@]}"; do gpg "${opts[@]}" --pinentry-mode ask --detach-sign --output "$p.sig" "$p"; done
gpg --verify SHA256SUMS.asc SHA256SUMS
ls -l SHA256SUMS SHA256SUMS.asc ./*.sig
