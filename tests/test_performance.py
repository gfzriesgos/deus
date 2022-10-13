#!/usr/bin/env python3

# Copyright © 2021-2022 Helmholtz Centre Potsdam GFZ German Research Centre for
# Geosciences, Potsdam, Germany
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may not
# use this file except in compliance with the License. You may obtain a copy of
# the License at
#
# https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations under
# the License.

"""
Test classes to run deus for performance reasons.
"""
import datetime
import pathlib
import subprocess
import unittest


class TestPerformance(unittest.TestCase):
    """
    Test class to run deus as a command line tool.
    """

    def test_deus_with_ts_shakemap_for_performance(self):
        """
        Runs deus with a tsunami shakemap.
        The important point here is how long it takes.
        (And maybe we need to speed things up).
        """
        schema = "SARA_v1.0"

        current_dir = pathlib.Path(__file__).absolute().parent

        testinput_dir = current_dir / "fixtureinputs" / "performance"
        test_shakemap = testinput_dir / "shakemap_ts.xml"
        test_exposure_file = testinput_dir / "exposure_so_far.json"
        test_fragility_file = testinput_dir / "fragility_suppasri.json"

        output_dir = current_dir / "testoutputs"

        merged_output_filename = output_dir / "merged_ts_perf.json"

        if not output_dir.exists():
            output_dir.mkdir()

        if merged_output_filename.exists():
            merged_output_filename.unlink()

        start = datetime.datetime.now()

        subprocess.run(
            [
                "python3",
                current_dir.parent / "deus.py",
                "--merged_output_file",
                merged_output_filename,
                test_shakemap,
                test_exposure_file,
                schema,
                test_fragility_file,
            ],
            check=True,
        )

        end = datetime.datetime.now()

        delta = end - start

        total_seconds = delta.total_seconds()

        time_ok_seconds = 60

        self.assertLess(total_seconds, time_ok_seconds)


if __name__ == "__main__":
    unittest.main()
