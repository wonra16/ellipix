#!/usr/bin/env bash
# Ellipix package signing key: made ON THE OWNER'S OWN MACHINE, protected by a passphrase the owner types into gpg's
# own prompt (pinentry). Nothing secret is written to the repo, to a log, or passed on a command line.
#
#   bash packaging/desktop/linux/anahtar-olustur.sh "Ellipix Package Signature <paket@ornek.com>"
#
# Result: the private key stays in ~/.gnupg; only the PUBLIC key is exported to packaging/desktop/linux/ellipix-paket.pub.asc
# (commit that one file so users can verify). Back up the private key yourself, offline (README.md, "Signing key").
set -euo pipefail
uid="${1:?usage: anahtar-olustur.sh \"Name <email>\"}"
here="$(cd "$(dirname "$0")" && pwd)"
if gpg --list-secret-keys "$uid" >/dev/null 2>&1; then
  echo "a key for $uid already exists; not making a second one" >&2
else
  # ed25519 signing key, 3 years; gpg asks for the passphrase itself (twice) and never shows it
  gpg --quick-generate-key "$uid" ed25519 sign 3y
fi
fpr="$(gpg --with-colons --list-secret-keys "$uid" | awk -F: '/^fpr:/ {print $10; exit}')"
gpg --armor --export "$fpr" > "$here/ellipix-paket.pub.asc"
echo "public key: $here/ellipix-paket.pub.asc"
echo "fingerprint: $fpr   (put this in the release notes / download page)"
