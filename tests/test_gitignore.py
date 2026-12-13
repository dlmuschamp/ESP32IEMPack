"""Regression checks for ignored output and includable project sources.

Run with: python -m unittest discover -s tests
Paths are synthetic where useful: check-ignore --no-index needs no files and
also checks policy for assets already tracked in Git.
"""

from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOWNLOADS = "KiCad/Custom_Part_Downloads/"
BUNDLE = DOWNLOADS + "LIB_PTN09S2-H10120K1A/"
PART = BUNDLE + "PTN09S2-H10120K1A/"


class GitignoreTests(unittest.TestCase):
    def assert_policy(self, paths, *, ignored):
        for path in paths:
            with self.subTest(path=path, ignored=ignored):
                result = subprocess.run(
                    ["git", "check-ignore", "--no-index", "--quiet", "--", path],
                    cwd=ROOT, capture_output=True, text=True, check=False,
                )
                self.assertIn(result.returncode, (0, 1), result.stderr)
                self.assertEqual(
                    result.returncode, 0 if ignored else 1,
                    f"{path}: expected {'ignored' if ignored else 'includable'}",
                )

    def test_generated_build_and_editor_state(self):
        self.assert_policy([
            "build/esp32iem.bin", "firmware_out/receiver.bin",
            ".cache/clangd/index/cache", "compile_commands.json", "sdkconfig.old",
            "main/sdkconfig.old", "KiCad/RX_SKETCHES/receiver.kicad_prl",
            "KiCad/TX_SKETCHES/transmitter-backups/backup.zip",
            "KiCad/RX_SKETCHES/.history/snapshot.kicad_pcb",
            "KiCad/TX_SKETCHES/~transmitter.kicad_pcb.lck",
            "README.pdf", "README.html", "README.tex", "README.typ",
            "KiCad/RX_SKETCHES/receiver-erc.json",
            "KiCad/TX_SKETCHES/transmitter-drc.rpt",
            DOWNLOADS + "LIB_PTN09S2-H10120K1A.zip",
            DOWNLOADS + "another-vendor/download.zip",
        ], ignored=True)

    def test_manufacturing_intermediates_and_archives(self):
        for board in ("RX", "TX"):
            base = f"KiCad/{board}_SKETCHES/jlcpcb/"
            self.assert_policy([
                base + "archive_20260904_225834/gerber/top.gbr",
                base + "archive_future/production_files/BOM.csv",
                base + "gerber/top.gbr", base + "project.db-wal",
                base + "project.db-shm", base + "project.db-journal",
            ], ignored=True)

    def test_foreign_cad_bundle_formats(self):
        self.assert_policy([
            PART + directory + "/example.asset"
            for directory in (
                "Allegro", "Altair", "Altium", "CADSTAR", "CR-5000",
                "CR-8000", "Capture", "CircuitStudio", "DesignSpark PCB PRO",
                "DesignSpark PCB", "DipTrace", "EAGLE", "Easy-PC", "EasyEDA",
                "OrCAD_Allegro16", "PADS", "Proteus", "Pulsonix", "Quadcept",
                "SOLIDWORKS PCB", "TARGET 3001!", "Xpedition", "eCADSTAR",
                "xDX Designer",
            )
        ], ignored=True)

    def test_firmware_and_document_sources(self):
        self.assert_policy([
            "CMakeLists.txt", "main/CMakeLists.txt", "main/rx.c", "main/tx.c",
            "main/rig_shared.h", "main/debugging/square_wave_test.c",
            "main/debugging/rx_temp_debug.h", "main/debugging/README.txt",
            "sdkconfig", ".clangd", "README.org", "docs/hardware_revisions.org",
            "docs/images/rx-pcb-layout.png",
            "concept_sketches/RX_PACK_CONCEPT_SKETCH_V2.jpg",
        ], ignored=False)

    def test_hardware_and_custom_library_sources(self):
        paths = [
            DOWNLOADS + "custom.kicad_sym",
            DOWNLOADS + "custom.pretty/custom.kicad_mod",
            DOWNLOADS + "models/custom.step", DOWNLOADS + "models/custom.stp",
            DOWNLOADS + "license.txt", BUNDLE + "license.txt",
            PART + "3D/PTN09S2-H10120K1A.stp",
            PART + "3D/custom.step",
        ]
        paths += [PART + "KiCad/part." + suffix for suffix in (
            "kicad_sym", "kicad_mod", "lib", "mod", "dcm",
        )]
        for board in ("RX", "TX"):
            base = f"KiCad/{board}_SKETCHES/"
            stem = base + f"ESP_32_IEM_RIG_{board}_VER_1.0"
            paths += [stem + suffix for suffix in (
                ".kicad_pcb", ".kicad_sch", ".kicad_pro",
            )]
            paths += [base + "fp-lib-table", base + "sym-lib-table"]
        self.assert_policy(paths, ignored=False)

    def test_current_manufacturing_deliverables(self):
        for board in ("RX", "TX"):
            base = f"KiCad/{board}_SKETCHES/jlcpcb/production_files/"
            stem = f"ESP_32_IEM_RIG_{board}_VER_1.0"
            self.assert_policy([
                f"KiCad/{board}_SKETCHES/jlcpcb/project.db",
            ], ignored=False)
            self.assert_policy([
                base + "BOM-" + stem + ".csv",
                base + "CPL-" + stem + ".csv",
                base + "GERBER-" + stem + ".zip",
            ], ignored=False)


if __name__ == "__main__":
    unittest.main()
