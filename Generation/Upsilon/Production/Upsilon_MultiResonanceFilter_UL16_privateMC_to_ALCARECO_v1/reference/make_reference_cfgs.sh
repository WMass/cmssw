#!/bin/bash
# Regenerates the reference cfgs of this directory (cmsDriver --no_exec).
# Steps 1, 2 and 4 in CMSSW_10_6_17_patch1 (this branch), step 3 in
# CMSSW_8_0_36_UL_patch2 (slc7_amd64_gcc530): the RunIISummer20UL16 chain of the
# central Upsilon_MultiResonanceFilter samples, as the D* reference chain, with
#   - GEN-SIM: the Geant4 stepper precision of the D* and gun private samples;
#   - RECO+ALCA: ALCA:TkAlUpsilonMuMu, CustomiseMCJpsiX.keepMCTruth and the
#     ALCARECO split level 1 (only the ALCARECO is written).
# usage: make_reference_cfgs.sh 106   (in a CMSSW_10_6_17_patch1 environment)
#        make_reference_cfgs.sh 80    (in a CMSSW_8_0_36_UL_patch2 environment)
set -e
N=UpsilonMultiResonance_TuneCP5
if [ "$1" == "106" ]; then
  for BIN in Pt0to8 Pt8to13 Pt13toInf; do
    cmsDriver.py Configuration/GenProduction/python/Upsilon_MultiResonanceFilter_${BIN}_TuneCP5_13TeV_pythia8_cfi.py \
      --python_filename ${N}_${BIN}_GENSIM_cfg.py --eventcontent RAWSIM --datatier GEN-SIM \
      --fileout file:${N}_GENSIM.root --conditions 106X_mcRun2_asymptotic_v13 \
      --beamspot Realistic25ns13TeV2016Collision \
      --customise_commands 'process.g4SimHits.MagneticField.ConfGlobalMFM.OCMS.StepperParam.DeltaOneStep = 1e-5\nprocess.g4SimHits.MagneticField.ConfGlobalMFM.OCMS.StepperParam.DeltaIntersection = 1e-6' \
      --step GEN,SIM --geometry DB:Extended --era Run2_2016 --runUnscheduled --mc -n 1000 --no_exec
  done
  cmsDriver.py step2 --python_filename ${N}_DIGIPremix_cfg.py --eventcontent PREMIXRAW --datatier GEN-SIM-DIGI \
    --filein file:${N}_GENSIM.root --fileout file:${N}_DIGIPremix.root --conditions 106X_mcRun2_asymptotic_v13 \
    --step DIGI,DATAMIX,L1,DIGI2RAW --procModifiers premix_stage2 --geometry DB:Extended --datamix PreMix --era Run2_2016 \
    --pileup_input dbs:/Neutrino_E-10_gun/RunIISummer20ULPrePremix-UL16_106X_mcRun2_asymptotic_v13-v1/PREMIX \
    --runUnscheduled --mc -n -1 --no_exec
  cmsDriver.py step4 --python_filename ${N}_RECOALCA_cfg.py --eventcontent ALCARECO --datatier ALCARECO \
    --filein file:${N}_HLT.root --fileout file:${N}_RECOALCA.root --conditions 106X_mcRun2_asymptotic_v13 \
    --customise Configuration/DataProcessing/Utils.addMonitoring,Alignment/CommonAlignmentProducer/CustomiseMCJpsiX.keepMCTruth,Alignment/CommonAlignmentProducer/alcarecoSplitLevel.setAlcaRecoSplitLevel \
    --step RAW2DIGI,L1Reco,RECO,RECOSIM,ALCA:TkAlUpsilonMuMu --geometry DB:Extended --era Run2_2016 --runUnscheduled --mc -n -1 --no_exec
elif [ "$1" == "80" ]; then
  cmsDriver.py step3 --python_filename ${N}_HLT_cfg.py --eventcontent RAWSIM \
    --outputCommand 'keep *_mix_*_*,keep *_genPUProtons_*_*' --datatier GEN-SIM-RAW \
    --inputCommands 'keep *,drop *_*_BMTF_*,drop *PixelFEDChannel*_*_*_*' \
    --filein file:${N}_DIGIPremix.root --fileout file:${N}_HLT.root \
    --conditions 80X_mcRun2_asymptotic_2016_TrancheIV_v6 \
    --customise_commands 'process.source.bypassVersionCheck = cms.untracked.bool(True)' \
    --step HLT:25ns15e33_v4 --geometry DB:Extended --era Run2_2016 --mc -n -1 --no_exec
else
  echo "usage: $0 106|80" >&2; exit 1
fi
