import subprocess
import sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root))
from tools.ensure_ffmpeg import ensure
ensure(root)
if len(sys.argv) != 2:
    raise SystemExit("Drag your Windows screen recording onto compress_video.bat.")
output = root.parent / "12_开发演示视频.mp4"
subprocess.run([str(root / "runtime/ffmpeg/bin/ffmpeg.exe"), "-n", "-i", sys.argv[1],
    "-vf", "scale=1280:-2", "-c:v", "libx264", "-crf", "28", "-preset", "medium",
    "-c:a", "aac", "-b:a", "64k", str(output)], check=True)
print("Output bytes:", output.stat().st_size)
if output.stat().st_size > 200 * 1024 * 1024:
    raise SystemExit("Output is above 200MB; increase CRF or shorten the recording.")
