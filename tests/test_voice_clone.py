import json
import os
import subprocess
import sys
from pathlib import Path

# Resolve the script relative to this test file (repo root), not relative to
# pytest's tmp_path: the old "../audio_pipeline/..." path was resolved against
# tmp_path, where no such directory exists.
SCRIPT = Path(__file__).resolve().parents[1] / "audio_pipeline" / "voice_clone_adapt.py"

def test_voice_clone_execution(tmp_path: Path):
    # Prepare dummy reference and instrumental wav files (empty files suffice for placeholder)
    ref = tmp_path / "ref.wav"
    instr = tmp_path / "instr.wav"
    ref.write_bytes(b"RIFF\x00\x00\x00WAVEfmt ")
    instr.write_bytes(b"RIFF\x00\x00\x00WAVEfmt ")
    # Run the voice_clone_adapt script
    # VOICE_CLONE_STUB=1 exercises the pipeline plumbing (paths, metadata)
    # without downloading the multi-GB XTTS-v2 model or hitting its
    # interactive ToS prompt, which fails under CI's non-interactive stdin.
    env = {**os.environ, "VOICE_CLONE_STUB": "1"}
    result = subprocess.run([sys.executable, str(SCRIPT), str(ref), str(instr)], cwd=tmp_path, capture_output=True, text=True, env=env)
    assert result.returncode == 0, f"Script failed: {result.stderr}"
    # Verify metadata file exists and contains expected keys.
    # process_voice() writes to <work_root>/<ref-stem>/voice_metadata.json and
    # defaults work_root to "voice_output" (relative to cwd).
    meta_path = tmp_path / "voice_output" / "ref" / "voice_metadata.json"
    assert meta_path.is_file()
    meta = json.loads(meta_path.read_text())
    assert "cloned_voice" in meta and "final_mix" in meta and "confidence" in meta
