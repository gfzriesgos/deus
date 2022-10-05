#!/bin/bash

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

python3 volcanus.py \
    --merged_output_file merged_output.json \
    tests/fixtureinputs/ashfall_shapefile/ashfall3.geojson \
    'load' \
    tests/fixtureinputs/exposure_latacunga.json \
    'Torres_Corredor_et_al_2017' \
    tests/fixtureinputs/fragility_torres_corredor.json
