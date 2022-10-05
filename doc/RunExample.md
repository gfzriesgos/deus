# Run deus

An example run of deus you can find in the run.sh file:

```shell
#!/bin/bash

python3 deus.py \
    --merged_output_file merged_output.json \
    tests/fixtureinputs/shakemap.xml \
    tests/fixtureinputs/exposure_from_assetmaster.json \
    'SARA_v1.0' \
    tests/fixtureinputs/fragility_sara.json
  ```

This script runs deus. It uses:
- The test input `shakemap.xml` as intensity input.
  This is an earthquake shakemap with an regular grid.
  You can read about [intensity files](IntensityFile.md) or 
  the [shakemap](EarthQuakeShakemap.md) in particular.
- The test input `exposure_sara` file as [exposure model](ExposureModel.md) input.
  It includes only 3 or 4 cells in chile with a bunch of buildings.
- `SARA.0` as input schema for the exposure. This is necessary at the moment
  as there is no schema explicitly named in the exposure model.
  It is used to [map the given taxonomy to another schema](SchemaMapping.md).
- The test input `fragility_sara.json` to provide the [fragility functions](FragilityFunctions.md).

And it creates one output. We call it merged output as it combines
three originally sepertated outputs.
The output itself is relatively similar to the input exposure model,
but it contains now data with updated (increased) damage states, due to
the processing with the given intensities & fragility functions.

Due to the need of a schema mapping, it can also be the case that
the output schema is different from the input schema. This is the
case if the input exposure model was in an earthquake related schema,
and we needed to process tsunami related intensities. So the file is
then mapped to the tsunami related schema as well.

Additionally the new output file contains information about the transitions
that were done when processing the given intensities.
More information about that can be found in [damage state transitions](DamageStateTransitions.md).

Last but not least the output file also contains information about the
economic damage that is related to the damage state transitions.
We aggregate the losses over one run - as well as over multiple ones
accumulated.
