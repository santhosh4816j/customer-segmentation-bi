"""
setup_project.py
Robust project scaffold generator (production-safe)
"""

import os
import shutil

PROJECT_ROOT = "customer_segmentation"

DIRECTORIES = [
    PROJECT_ROOT,
    os.path.join(PROJECT_ROOT, "engine"),
    os.path.join(PROJECT_ROOT, "templates"),
    os.path.join(PROJECT_ROOT, "static", "js"),
    os.path.join(PROJECT_ROOT, "static", "css"),
]

FILES = [
    "preprocess.py",
    "app.py",
    "requirements.txt",
    os.path.join("engine", "__init__.py"),
    os.path.join("engine", "metrics.py"),
    os.path.join("engine", "models.py"),
    os.path.join("templates", "index.html"),
    os.path.join("static", "js", "main.js"),
]


def create_dirs():
    print("\n📁 Creating directories...")
    for d in DIRECTORIES:
        os.makedirs(d, exist_ok=True)
        print(f"  ✅ {d}/")


def copy_files():
    print("\n📄 Copying files...")
    base_dir = os.path.dirname(os.path.abspath(__file__))

    for f in FILES:
        src = os.path.join(base_dir, f)
        dst = os.path.join(PROJECT_ROOT, f)

        try:
            if not os.path.exists(src):
                print(f"  ⚠️ Missing: {f}")
                continue

            # Ensure destination folder exists
            os.makedirs(os.path.dirname(dst), exist_ok=True)

            shutil.copy2(src, dst)
            print(f"  ✅ Copied: {f}")

        except Exception as e:
            print(f"  ❌ Failed: {f} → {e}")


def verify_structure():
    print("\n🔍 Verifying setup...")

    missing = []
    for f in FILES:
        path = os.path.join(PROJECT_ROOT, f)
        if not os.path.exists(path):
            missing.append(f)

    if missing:
        print("  ❌ Missing files:")
        for m in missing:
            print(f"     - {m}")
    else:
        print("  ✅ All files present!")


def main():
    print("=" * 60)
    print("🚀 Hybrid Denoised Clustering Framework Setup")
    print("=" * 60)

    create_dirs()
    copy_files()
    verify_structure()

    print("\n🎉 Setup complete!")
    print("\n👉 Next steps:")
    print("1. cd customer_segmentation")
    print("2. pip install -r requirements.txt")
    print("3. python app.py")
    print("\n👉 Open browser: http://127.0.0.1:5000")


if __name__ == "__main__":
    main()
