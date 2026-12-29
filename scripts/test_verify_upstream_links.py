#!/usr/bin/env python3
"""Offline tests for the optional upstream-link verifier."""
import contextlib
import io
import json
import subprocess
import unittest
from unittest.mock import patch

import verify_upstream_links as verifier


class VerifyTests(unittest.TestCase):
    def test_gh_unavailable_or_timeout(self):
        for exc in (FileNotFoundError("gh"), subprocess.TimeoutExpired("gh", 60)):
            with self.subTest(exc=exc), patch.object(verifier.subprocess, "run", side_effect=exc):
                self.assertIsNone(verifier.gh_commit("synthetic"))

    def test_gh_invalid_response(self):
        for response in ("not JSON", "{}", '{"commit":{"message":""}}'):
            with self.subTest(response=response), patch.object(
                verifier.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, response)
            ):
                self.assertIsNone(verifier.gh_commit("synthetic"))

    def test_exit_status(self):
        reg = {"new_0203": [{"commit": "synthetic", "subject": "example",
                             "file": "test.c", "file_sha256_rc2": "hash"}]}
        for commit, digest, expected in (
            ({"subject": "example"}, "hash", 0),
            (None, "hash", 2),
            ({"subject": "example"}, None, 2),
            ({"subject": "wrong"}, None, 1),
        ):
            with self.subTest(commit=commit, digest=digest), patch.object(verifier, "REG") as mock_reg, \
                 patch.object(verifier, "gh_commit", return_value=commit), \
                 patch.object(verifier, "raw_sha256", return_value=digest), \
                 contextlib.redirect_stdout(io.StringIO()):
                mock_reg.read_text.return_value = json.dumps(reg)
                self.assertEqual(verifier.main(), expected)


if __name__ == "__main__":
    unittest.main()
