"""Offline regression of the signed Ubuntu FFmpeg fallback; never executes apt."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "scripts/install_ci_ffmpeg.sh"


class CiFfmpegBootstrapTests(unittest.TestCase):
    def run_scenario(self, failures, install_fails=False, source_text="Types: deb\n"):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "ubuntu.sources"
            source.write_text(source_text)
            script = r'''
source "$1"
updates=0
# Each test case provides the number of refresh failures via globals, because
# function positional parameters are local to timeout().
fail_updates="$3"; fail_install="$4"
timeout() {
  printf 'CALL %s\n' "$*"
  if [[ "${*: -1}" == update ]]; then
    updates=$((updates + 1))
    if (( updates <= fail_updates )); then return 124; fi
  elif [[ "${*: -1}" == ffmpeg ]] && [[ "$fail_install" == 1 ]]; then
    return 100
  fi
  return 0
}
sleep() { :; }
install_ci_ffmpeg "$2" 420s
'''
            result = subprocess.run(
                ["bash", "-c", script, "scenario", str(HELPER), str(source),
                 str(failures), str(int(install_fails))],
                capture_output=True, text=True, timeout=10,
            )
            return result.returncode, [line for line in result.stdout.splitlines() if line.startswith("CALL ")]

    def test_refresh_success_install_only_signed_distribution_sources(self):
        result, calls = self.run_scenario(0)
        self.assertEqual(result, 0)
        self.assertEqual(len(calls), 2)
        self.assertTrue(calls[0].endswith("update"))
        self.assertTrue(calls[1].endswith("install -y --no-install-recommends ffmpeg"))
        for call in calls:
            for option in ("Dir::Etc::sourcelist=", "Dir::Etc::sourceparts=-",
                           "Acquire::AllowInsecureRepositories=false",
                           "Acquire::AllowDowngradeToInsecureRepositories=false",
                           "APT::Get::AllowUnauthenticated=false"):
                self.assertIn(option, call)
        self.assertIn("APT::Update::Error-Mode=any", calls[0])

    def test_one_timeout_retries_then_installs(self):
        result, calls = self.run_scenario(1)
        self.assertEqual(result, 0)
        self.assertEqual(sum(call.endswith("update") for call in calls), 2)
        self.assertTrue(calls[-1].endswith("ffmpeg"))

    def test_two_update_failures_never_install(self):
        result, calls = self.run_scenario(2)
        self.assertNotEqual(result, 0)
        self.assertEqual(len(calls), 2)
        self.assertTrue(all(call.endswith("update") for call in calls))

    def test_install_failure_propagates(self):
        result, calls = self.run_scenario(0, install_fails=True)
        self.assertNotEqual(result, 0)
        self.assertEqual(len(calls), 2)

    def test_explicit_insecure_source_fails_before_attempt(self):
        result, calls = self.run_scenario(0, source_text="Types: deb\nTrusted: yes\n")
        self.assertNotEqual(result, 0)
        self.assertEqual(calls, [])

    def test_two_active_workflows_use_helper_preserve_real_checks(self):
        ci = (ROOT / ".github/workflows/ci.yml").read_text()
        gate = (ROOT / ".github/workflows/v2-main-production-safety-gate.yml").read_text()
        self.assertIn("bash scripts/install_ci_ffmpeg.sh 420s", ci)
        self.assertIn("bash scripts/install_ci_ffmpeg.sh 1200s", gate)
        self.assertIn("/usr/bin/ffmpeg -hide_banner -version", ci)
        self.assertIn("/usr/bin/ffprobe -hide_banner -version", ci)
        self.assertIn("v2/yedekler_quality_review.py --self-test", ci)
        self.assertIn("ffmpeg -hide_banner -filters", gate)
        self.assertIn("for encoder in mpeg4 aac srt", gate)
        self.assertIn("sha256sum -c -", gate)
        helper = HELPER.read_text()
        self.assertNotIn("--allow-unauthenticated", helper)
        self.assertIn("/etc/apt/sources.list.d/ubuntu.sources", helper)
