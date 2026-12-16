import FWCore.ParameterSet.Config as cms

# AlCaReco for track based alignment using UpsilonMuMu events
OutALCARECOTkAlUpsilonMuMu_noDrop = cms.PSet(
    SelectEvents = cms.untracked.PSet(
        SelectEvents = cms.vstring('pathALCARECOTkAlUpsilonMuMu')
    ),
    outputCommands = cms.untracked.vstring(
        'keep *_ALCARECOTkAlUpsilonMuMu_*_*',                  ## daughter tracks + extras + hits + clusters
        'keep *_ALCARECOTkAlUpsilonMuMuResonances_*_*',        ## Upsilon candidates, legs are shallow clones of the relinked muons
        'keep *_ALCARECOTkAlUpsilonMuMuMuons_*_*',             ## loose muons relinked to the cloned tracks, their standalone/global/refit tracks, track -> muon association
        'keep *_ALCARECOTkAlUpsilonMuMuDeDxHarmonic2_*_*',     ## dE/dx strip Harmonic2
        'keep *_ALCARECOTkAlUpsilonMuMuDeDxPixelHarmonic2_*_*',## dE/dx pixel Harmonic2
        'keep *_ALCARECOTkAlUpsilonMuMuDeDxAllHarmonic2_*_*',  ## dE/dx joint strip+pixel
        'keep L1AcceptBunchCrossings_*_*_*',
        'keep L1GlobalTriggerReadoutRecord_gtDigis_*_*',
        'keep *_TriggerResults_*_*',
        'keep DcsStatuss_scalersRawToDigi_*_*',
        'keep *_offlinePrimaryVertices_*_*')
)

from Alignment.CommonAlignmentProducer.TkAlExtraEventContent_cff import TkAlTriggerOutputCommands
OutALCARECOTkAlUpsilonMuMu_noDrop.outputCommands.extend(TkAlTriggerOutputCommands)

import copy
OutALCARECOTkAlUpsilonMuMu = copy.deepcopy(OutALCARECOTkAlUpsilonMuMu_noDrop)
OutALCARECOTkAlUpsilonMuMu.outputCommands.insert(0, "drop *")
