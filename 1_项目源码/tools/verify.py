"""启动前校验，仅允许将依赖安装到随包runtime。"""
import importlib
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root))
site_packages = root / "runtime/python/Lib/site-packages"
modules = ["fastapi", "uvicorn", "multipart", "pypdf", "docx", "jieba", "httpx", "sqlite3"]


def missing():
    failed = []
    for name in modules:
        try:
            importlib.import_module(name)
        except (ImportError, OSError):
            failed.append(name)
    return failed


try:
    from tools.ensure_ffmpeg import ensure
    ensure(root)
    env_file = root / "backend/.env"
    if not env_file.exists():
        env_file.write_text((root / "backend/.env.example").read_text(encoding="utf-8"), encoding="utf-8")
    failed = missing()
    if failed:
        print("Missing dependencies: " + ", ".join(failed))
        print("Repairing only the bundled runtime. Internet access is required.")
        requirements = root / "requirements-lock.txt"
        if not requirements.exists():
            requirements = root / "requirements.txt"
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "--target", str(site_packages),
                        "--no-warn-script-location", "-r", str(requirements)], check=True, timeout=240)
        # 已导入的旧模块会残留于当前进程；用新进程复测。
        subprocess.run([sys.executable, "-c", ";".join("import " + name for name in modules)], check=True, timeout=30)
    for name in ["ffmpeg.exe", "ffprobe.exe"]:
        if not (root / "runtime/ffmpeg/bin" / name).is_file():
            raise RuntimeError("Bundled " + name + " is missing. Extract the complete archive again.")
    print("Bundled Python and dependencies are ready.")
except Exception as exc:
    print("Runtime check failed: " + type(exc).__name__)
    print("Keep the full extracted folder. See README.md for repair instructions.")
    sys.exit(1)
