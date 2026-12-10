#!/usr/bin/env python3
"""Guard jcore ABI version header coverage and Linx target compiler checks."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
INCLUDE = ROOT / "include"
JCORE = INCLUDE / "jcore"


class TileOpAbiCompatibilityTest(unittest.TestCase):
    def _linx_compiler(self):
        compiler = os.environ.get("LINX_CXX") or os.environ.get("LINX_CLANG")
        if not compiler:
            self.skipTest("set LINX_CXX or LINX_CLANG to verify Linx target ABI macros")
        return compiler

    def _preprocess_with_linx(self, *extra_flags):
        compiler = self._linx_compiler()
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "probe.cpp"
            source.write_text('#include "jcore/abi_version.h"\n', encoding="utf-8")
            return subprocess.run(
                [compiler, "--target=linx64v5-unknown-linux-musl", "-x", "c++", "-E",
                 "-I", str(INCLUDE), *extra_flags, str(source)],
                text=True, capture_output=True,
            )

    def test_every_jcore_header_includes_abi_version(self):
        headers = [
            path.relative_to(INCLUDE)
            for path in sorted(JCORE.rglob("*"))
            if path.is_file() and path.suffix in (".h", ".hpp")
        ]
        self.assertGreater(len(headers), 0)
        for header in headers:
            if header == Path("jcore/abi_version.h"):
                continue
            with self.subTest(header=str(header)):
                lines = (INCLUDE / header).read_text(encoding="utf-8").splitlines()
                self.assertIn('#include "jcore/abi_version.h"', [line.strip() for line in lines])

    def test_linx_compiler_accepts_compatible_abi(self):
        result = self._preprocess_with_linx()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_linx_compiler_rejects_missing_or_mismatched_abi(self):
        missing = self._preprocess_with_linx("-U__linx_tileop_abi_min__")
        self.assertNotEqual(missing.returncode, 0, missing.stderr)
        self.assertIn("Linx compiler does not advertise the TileOP ABI range", missing.stderr)

        for flags in (
            ("-U__linx_tileop_abi_min__", "-D__linx_tileop_abi_min__=2",
             "-U__linx_tileop_abi_max__", "-D__linx_tileop_abi_max__=3"),
            ("-U__linx_tileop_abi_min__", "-D__linx_tileop_abi_min__=0",
             "-U__linx_tileop_abi_max__", "-D__linx_tileop_abi_max__=0"),
        ):
            with self.subTest(flags=flags):
                mismatch = self._preprocess_with_linx(*flags)
                self.assertNotEqual(mismatch.returncode, 0, mismatch.stderr)
                self.assertIn("Incompatible Linx compiler and TileOP ABI versions", mismatch.stderr)


if __name__ == "__main__":
    unittest.main()
