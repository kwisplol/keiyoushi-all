#!/usr/bin/env python3
"""Rebuild 4ucomics.jar from embedded sources (extension + compile-time stubs)."""
import base64, io, os, subprocess, tarfile, tempfile, zipfile

DATA = """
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
"""

KEYSTORE = """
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
"""

def run(*args, **kw):
    subprocess.run(args, check=True, **kw)

def main():
    raw = base64.b64decode(DATA)
    with tempfile.TemporaryDirectory() as td:
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as t:
            t.extractall(td)
        stub_src = []
        for dp, _, fns in os.walk(os.path.join(td, "stubs")):
            stub_src += [os.path.join(dp, f) for f in fns if f.endswith(".java")]
        src = []
        for dp, _, fns in os.walk(os.path.join(td, "src")):
            src += [os.path.join(dp, f) for f in fns if f.endswith(".java")]
        stub_classes = os.path.join(td, "stub-classes")
        classes = os.path.join(td, "classes")
        os.makedirs(stub_classes); os.makedirs(classes)
        run("javac", "--release", "8", "-d", stub_classes, *sorted(stub_src))
        run("javac", "--release", "8", "-cp", stub_classes, "-d", classes, *sorted(src))
        unsigned = os.path.join(td, "unsigned.jar")
        with zipfile.ZipFile(unsigned, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(os.path.join(td, "AndroidManifest.xml"), "AndroidManifest.xml")
            for dp, _, fns in os.walk(classes):
                for f in sorted(fns):
                    p = os.path.join(dp, f)
                    z.write(p, os.path.relpath(p, classes))
        ks = os.path.join(td, "ext.keystore")
        with open(ks, "wb") as f:
            f.write(base64.b64decode(KEYSTORE))
        out = os.path.abspath("4ucomics.jar")
        run("jarsigner", "-keystore", ks, "-storepass", "changeit", "-keypass", "changeit",
            "-signedjar", out, unsigned, "ext")
    print("4ucomics.jar written")

if __name__ == "__main__":
    main()
