#!/bin/sh
# Install the patched driver, or take it out again with "sh install.sh remove".

dir=/System/Library/Extensions/AppleNDRV
name=ATYWhelkFix.bundle

die()
{
	echo "$*" >&2
	exit 1
}

cd "`dirname "$0"`" || exit 1

case "$1" in
remove)
	[ -d "$dir/$name" ] || die "not installed"
	sudo rm -r "$dir/$name" || die "could not remove it"
	sudo touch /System/Library/Extensions
	echo "Removed. Restart to go back to Apple's driver."
	exit 0
	;;
"")
	;;
*)
	die "usage: sh install.sh [remove]"
	;;
esac

[ "`sw_vers -productVersion`" = 10.5.8 ] || die "this is for Mac OS X 10.5.8"
ioreg -l -w0 -p IOService | grep 'ATY,Whelk' >/dev/null ||
    die "no ATY,Whelk card (Radeon 9600 XT) in this machine"

tmp=`mktemp -d /tmp/whelkfix.XXXXXX` || exit 1
trap 'rm -rf "$tmp"' 0
python mkfix.py "$dir/ATIDriver.bundle/Contents/MacOS/ATIDriver" \
    "$tmp/$name" || exit 1

if [ -d "$dir/$name" ]; then
	sudo rm -r "$dir/$name" || die "could not replace the old one"
fi
sudo cp -R "$tmp/$name" "$dir/" &&
sudo chown -R root:wheel "$dir/$name" &&
sudo chmod -R go-w,a+rX "$dir/$name" ||
    die "could not install; run \"sh install.sh remove\""
sudo touch /System/Library/Extensions
echo "Installed. Restart to use it."
