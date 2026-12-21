#!/usr/bin/env python3
"""Rebuild 4ucomics.jar from embedded sources (extension + compile-time stubs)."""
import base64, io, os, subprocess, tarfile, tempfile, zipfile

DATA = """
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
mOcv9Pw/KQR0uAAYAQA=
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
