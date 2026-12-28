#!/usr/bin/env python
"""Build ATYWhelkFix.bundle from the ATIDriver that came with Mac OS X 10.5.8.

usage: mkfix.py [ATIDriver [bundle]]

Works with the Python 2.5 of Leopard and with Python 3.
"""
import os
import struct
import sys

try:
	from hashlib import sha1
except ImportError:
	from sha import new as sha1

SOURCE = '/System/Library/Extensions/AppleNDRV/ATIDriver.bundle/Contents/MacOS/ATIDriver'
SOURCE_SHA1 = '0520da2d6a857f80f3a67640206e603d196c5125'
RESULT_SHA1 = '5ae7ce3238658f4139e419df8cc2b69e9ca63a20'

START, END = 0x39be50, 0x3b4870		# ATY,Whelk 1.0.1f87 in ATIDriver
BASE = 0x3c7f4000			# address the listing was made at
CODE_OFF, CODE_LEN = 1744, 93768
DATA_OFF, DATA_LEN = 95520, 7397
SECTION = 40				# first PEF section header

H_DDC, H_HPD = 0x3c80b520, 0x3c80b5a0	# from "make"
CALLS = [	# call site, what it calls now, what it shall call
	(0x3c7fb54c, 0x3c8024ec, H_DDC),
	(0x3c7fb598, 0x3c8024ec, H_DDC),
	(0x3c7fb5e4, 0x3c8024ec, H_DDC),
	(0x3c7fc9f4, 0x3c7fffec, H_HPD),
]

PLIST = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>CFBundleDevelopmentRegion</key>
	<string>English</string>
	<key>CFBundleExecutable</key>
	<string>ATYWhelkFix</string>
	<key>CFBundleIdentifier</key>
	<string>org.snowrabbit.ndrv.ATYWhelkFix</string>
	<key>CFBundleName</key>
	<string>ATYWhelkFix</string>
	<key>CFBundleVersion</key>
	<string>1.0</string>
	<key>IONDRVFileMatching</key>
	<dict>
		<key>IONameMatch</key>
		<string>ATY,Whelk*</string>
	</dict>
</dict>
</plist>
'''


def read(path):
	f = open(path, 'rb')
	try:
		return f.read()
	finally:
		f.close()


def write(path, data):
	f = open(path, 'wb')
	try:
		f.write(data)
	finally:
		f.close()


def word(v):
	return struct.pack('>I', v & 0xffffffff)


def replace(buf, off, old, new):
	"""Replace old by new at off, or stop if something else is there."""
	if buf[off:off + len(old)] != old:
		sys.exit('unexpected contents at 0x%x' % off)
	return buf[:off] + new + buf[off + len(old):]


def call(site, target):
	return word(0x48000001 | ((target - site) & 0x03fffffc))


def fix(driver, hook):
	pef = driver[START:END]
	code = pef[:CODE_OFF + CODE_LEN] + hook
	for site, old, new in CALLS:
		code = replace(code, site - BASE, call(site, old), call(site, new))
	code += word(0)[:1] * (-len(code) % 16)

	size = CODE_LEN + len(hook)
	code = replace(code, SECTION + 8, word(CODE_LEN) * 3, word(size) * 3)
	code = replace(code, SECTION + 28 + 8, word(DATA_LEN), word(7400 + 64))
	code = replace(code, SECTION + 28 + 20, word(DATA_OFF), word(len(code)))

	# 1.0.1f87 to 1.0.1f92, or Mac OS X keeps the one it has.
	data = pef[DATA_OFF:]
	old = word(0x01018057)
	return code + replace(data, data.index(old), old, word(0x0101805c))


def main(argv):
	source, bundle = SOURCE, 'ATYWhelkFix.bundle'
	if len(argv) > 1:
		source = argv[1]
	if len(argv) > 2:
		bundle = argv[2]

	driver = read(source)
	if sha1(driver).hexdigest() != SOURCE_SHA1:
		sys.exit('%s is not the ATIDriver of Mac OS X 10.5.8' % source)
	hook = read(os.path.join(os.path.dirname(os.path.abspath(argv[0])), 'hook.bin'))
	result = fix(driver, hook)
	if sha1(result).hexdigest() != RESULT_SHA1:
		sys.exit('the result differs from the driver that was tested')

	macos = os.path.join(bundle, 'Contents', 'MacOS')
	if os.path.exists(bundle):
		sys.exit('%s exists already' % bundle)
	os.makedirs(macos)
	write(os.path.join(macos, 'ATYWhelkFix'), result)
	os.chmod(os.path.join(macos, 'ATYWhelkFix'), 493)	# 0755
	write(os.path.join(bundle, 'Contents', 'Info.plist'), PLIST.encode('ascii'))
	print('made %s' % bundle)


main(sys.argv)
