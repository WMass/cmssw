#!/bin/bash
set -eu
cmsRun "${SCRAM_TEST_PATH}/testDstAlcaPersistence_cfg.py" outputFile=dst_alca_persistence.root
python "${SCRAM_TEST_PATH}/checkDstAlcaPersistence.py" dst_alca_persistence.root --synthetic
