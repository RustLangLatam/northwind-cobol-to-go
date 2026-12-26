# Checks the integrity of the published Milton Prism deliverable.
# Prints the SHA-256 of deliverable.zip and manifest.json and checks them against the values
# published in the README, then checks every manifest row (size and SHA-256) against the ZIP
# entries, with no file missing, extra or duplicated. With an optional directory (the ZIP
# unpacked), it also checks every file under it against the manifest.
# Usage: python3 -I verify.py [unpacked-dir]   (run from the repository root)
# Needs only the Python 3 standard library.
import hashlib, json, os, sys, zipfile

PUBLISHED = {
    "deliverable.zip": "7a6eabde3d82fc2a5c8a78642db05e749288e4b18030a09272c9be808a134ef2",
    "manifest.json": "1d12254d0b71162771bc115c9a60b7fbdc40805af95e2386cff20a6037b988ea",
}
HERE = os.path.dirname(os.path.abspath(__file__))


def fail(msg):
    print("FAIL " + msg)
    sys.exit(1)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def check_tree(tree, rows):
    found = set()
    for root, _, fs in os.walk(tree):
        for f in fs:
            found.add(os.path.relpath(os.path.join(root, f), tree).replace(os.sep, "/"))
    if found != set(rows):
        fail("tree file set: missing %d, extra %d" % (len(set(rows) - found), len(found - set(rows))))
    for p, r in rows.items():
        full = os.path.join(tree, p)
        if os.path.getsize(full) != r["size"] or sha256_file(full) != r["sha256"]:
            fail("tree file " + p)
    print("tree: %d files under %s, all match" % (len(found), tree))


def main(tree=None):
    for name, want in PUBLISHED.items():
        got = sha256_file(os.path.join(HERE, name))
        print("%s sha256 %s" % (name, got))
        if got != want:
            fail("%s digest differs from the published %s" % (name, want))

    with open(os.path.join(HERE, "manifest.json")) as f:
        files = json.load(f)["files"]
    rows = {r["path"]: r for r in files}
    if len(rows) != len(files):
        fail("manifest has duplicate paths")

    with zipfile.ZipFile(os.path.join(HERE, "deliverable.zip")) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != set(rows):
            fail("zip file set: missing %d, extra %d" % (len(set(rows) - set(names)), len(set(names) - set(rows))))
        for n in names:
            data = z.read(n)
            if len(data) != rows[n]["size"] or hashlib.sha256(data).hexdigest() != rows[n]["sha256"]:
                fail("zip file " + n)
    print("zip: %d files in the manifest, %d in the ZIP, all match" % (len(rows), len(names)))

    if tree is not None:
        check_tree(tree, rows)
    print("OK")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        fail("usage: verify.py [unpacked-dir]")
    main(*sys.argv[1:2])
