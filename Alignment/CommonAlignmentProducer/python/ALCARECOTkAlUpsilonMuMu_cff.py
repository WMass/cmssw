# AlCaReco for track based alignment using Upsilon->MuMu events
import FWCore.ParameterSet.Config as cms

import HLTrigger.HLTfilters.hltHighLevel_cfi
ALCARECOTkAlUpsilonMuMuHLT = HLTrigger.HLTfilters.hltHighLevel_cfi.hltHighLevel.clone(
    andOr = True, ## choose logical OR between Triggerbits
    eventSetupPathsKey = 'TkAlUpsilonMuMu',
    throw = False # tolerate triggers stated above, but not available
    )

# DCS partitions
# "EBp","EBm","EEp","EEm","HBHEa","HBHEb","HBHEc","HF","HO","RPC"
# "DT0","DTp","DTm","CSCp","CSCm","CASTOR","TIBTID","TOB","TECp","TECm"
# "BPIX","FPIX","ESp","ESm"
import DPGAnalysis.Skims.skim_detstatus_cfi
ALCARECOTkAlUpsilonMuMuDCSFilter = DPGAnalysis.Skims.skim_detstatus_cfi.dcsstatus.clone(
    DetectorType = cms.vstring('TIBTID','TOB','TECp','TECm','BPIX','FPIX',
                               'DT0','DTp','DTm','CSCp','CSCm'),
    ApplyFilter  = cms.bool(True),
    AndOr        = cms.bool(True),
    DebugOn      = cms.untracked.bool(False)
)

import Alignment.CommonAlignmentProducer.TkAlMuonSelectors_cfi
# Tight muon id and isolation of the stock stream; not scheduled, kept for the HI
# and PA clones of this stream. Both can be re-applied downstream on the stored
# relinked muons (ALCARECOTkAlUpsilonMuMuMuons below: full reco::Muon with its
# isolation and station matches, plus its global track).
ALCARECOTkAlUpsilonMuMuGoodMuons = Alignment.CommonAlignmentProducer.TkAlMuonSelectors_cfi.TkAlGoodIdMuonSelector.clone()
ALCARECOTkAlUpsilonMuMuRelCombIsoMuons = Alignment.CommonAlignmentProducer.TkAlMuonSelectors_cfi.TkAlRelCombIsoMuonSelector.clone(
    src = 'ALCARECOTkAlUpsilonMuMuGoodMuons',
    cut = '(isolationR03().sumPt + isolationR03().emEt + isolationR03().hadEt)/pt  < 0.3'

)
# Loose muon id and no isolation, as in TkAlJpsiMuMu.
ALCARECOTkAlUpsilonMuMuLooseMuons = Alignment.CommonAlignmentProducer.TkAlMuonSelectors_cfi.TkAlLooseIdMuonSelector.clone()

# Upsilon candidates from all muon-track pairs in the mass window (V0-pattern,
# as TkAlJpsiMuMu). 8.5-11.4 GeV: Upsilon(1S, 2S, 3S) and sidebands, the window
# of the UL2016 TkAlUpsilonMuMu productions (data 31Aug2023_UL2016_WMass and
# RunIISummer20UL16 MC, set there through customise commands). No charge
# requirement: the same-sign pairs are kept for the background, as in
# TkAlJpsiMuMu. Both tracks must be the innerTrack of a loose muon (muonSrc).
# Both tracks have pT > 2 GeV (provisional, see ALCARECOTkAlUpsilonMuMu below):
# applied to the pairs as well, so that no event is stored with a track whose
# partner failed the track pT cut and hence without a candidate.
ALCARECOTkAlUpsilonMuMuCandidates = cms.EDProducer('TwoBodyDecayCandidateProducer',
    src     = cms.InputTag('generalTracks'),
    muonSrc = cms.InputTag('ALCARECOTkAlUpsilonMuMuLooseMuons'),
    minMass        = cms.double(8.5),  ## GeV
    maxMass        = cms.double(11.4), ## GeV
    daughterMass   = cms.double(0.105),
    daughterPdgId  = cms.int32(13),    ## mu-
    motherPdgId    = cms.int32(553),   ## Upsilon(1S)
    applyChargeFilter      = cms.bool(False),
    charge                 = cms.int32(0),
    useUnsignedCharge      = cms.bool(True),
    applyAcoplanarityFilter = cms.bool(False),
    acoplanarDistance      = cms.double(1.0),
    minDaughterPt          = cms.double(2.0),  ## GeV
)

ALCARECOTkAlUpsilonMuMuTracks = cms.EDProducer('V0DaughterTrackProducer',
    src = cms.InputTag('ALCARECOTkAlUpsilonMuMuCandidates'),
)

import Alignment.CommonAlignmentProducer.AlignmentTrackSelectorWithIndexMap_cfi
# ptMin = 2 GeV (provisional; 3 GeV in the stock stream): 3 GeV removes the
# tracks of HLT_Mu7p5_Track2_Upsilon and HLT_Mu7p5_L2Mu2_Upsilon.
ALCARECOTkAlUpsilonMuMu = Alignment.CommonAlignmentProducer.AlignmentTrackSelectorWithIndexMap_cfi.AlignmentTrackSelectorWithIndexMap.clone(
    src = cms.InputTag('ALCARECOTkAlUpsilonMuMuTracks'),
    filter = True, ##do not store empty events
    applyBasicCuts = True,
    ptMin  = 2.,  ##GeV
    etaMin = -3.5,
    etaMax = 3.5,
    nHitMin = 0,
)
ALCARECOTkAlUpsilonMuMu.GlobalSelector.applyGlobalMuonFilter = False
ALCARECOTkAlUpsilonMuMu.GlobalSelector.applyIsolationtest    = False

# Loose muons with innerTrack re-pointed to the cloned tracks and the
# standalone/global/TeV-refit tracks cloned alongside, plus the
# track -> muon association (instance "trackToMuon"), as in TkAlJpsiMuMu.
from Alignment.AlCaRecoMuons.AlCaRecoMuonRelinker_cfi import AlCaRecoMuonRelinker
ALCARECOTkAlUpsilonMuMuMuons = AlCaRecoMuonRelinker.clone(
    muons          = 'ALCARECOTkAlUpsilonMuMuLooseMuons',
    selectedTracks = 'ALCARECOTkAlUpsilonMuMu',
)

# Candidates re-keyed onto the cloned tracks. The legs are
# reco::ShallowCloneCandidates whose master is the relinked muon
# (ALCARECOTkAlUpsilonMuMuMuons); leg.masterClone()->track() is the cloned track.
ALCARECOTkAlUpsilonMuMuResonances = cms.EDProducer('VertexCompositeCandidateRemapper',
    srcCandidates      = cms.InputTag('ALCARECOTkAlUpsilonMuMuCandidates'),
    selectedTracks     = cms.InputTag('ALCARECOTkAlUpsilonMuMu'),
    intermediateTracks = cms.InputTag('ALCARECOTkAlUpsilonMuMuTracks'),
    originalIndexMap   = cms.InputTag('ALCARECOTkAlUpsilonMuMu', 'originalIndex'),
    muonAssociation    = cms.InputTag('ALCARECOTkAlUpsilonMuMuMuons', 'trackToMuon'),
)

# dE/dx value maps projected onto the cloned track collection, for consistency
# with TkAlJpsiMuMu, which keeps them.
from Alignment.CommonAlignmentProducer.alcaDedxJointEstimator_cfi import alcaDedxJointEstimator
ALCARECOTkAlUpsilonMuMuDeDxHarmonic2 = cms.EDProducer('DeDxValueMapProjector',
    selectedTracks     = cms.InputTag('ALCARECOTkAlUpsilonMuMu'),
    intermediateTracks = cms.InputTag('ALCARECOTkAlUpsilonMuMuTracks'),
    sourceTracks       = cms.InputTag('generalTracks'),
    sourceValueMap     = cms.InputTag('dedxHarmonic2'),
    originalIndexMap   = cms.InputTag('ALCARECOTkAlUpsilonMuMu', 'originalIndex'),
)
ALCARECOTkAlUpsilonMuMuDeDxPixelHarmonic2 = ALCARECOTkAlUpsilonMuMuDeDxHarmonic2.clone(
    sourceValueMap = cms.InputTag('dedxPixelHarmonic2'),
)
ALCARECOTkAlUpsilonMuMuDeDxAllHarmonic2 = ALCARECOTkAlUpsilonMuMuDeDxHarmonic2.clone(
    sourceValueMap = cms.InputTag('alcaDedxJointEstimator'),
)

seqALCARECOTkAlUpsilonMuMu = cms.Sequence(
    ALCARECOTkAlUpsilonMuMuHLT +
    ALCARECOTkAlUpsilonMuMuDCSFilter +
    ALCARECOTkAlUpsilonMuMuLooseMuons +
    ALCARECOTkAlUpsilonMuMuCandidates +
    ALCARECOTkAlUpsilonMuMuTracks +
    ALCARECOTkAlUpsilonMuMu +
    ALCARECOTkAlUpsilonMuMuMuons +
    ALCARECOTkAlUpsilonMuMuResonances +
    alcaDedxJointEstimator +
    ALCARECOTkAlUpsilonMuMuDeDxHarmonic2 +
    ALCARECOTkAlUpsilonMuMuDeDxPixelHarmonic2 +
    ALCARECOTkAlUpsilonMuMuDeDxAllHarmonic2
)

# MiniAOD trigger objects (slimmedPatTrigger) for the accepted events
from Alignment.CommonAlignmentProducer.TkAlTriggerObjects_cff import *
seqALCARECOTkAlUpsilonMuMu += seqTkAlTriggerObjects

## customizations for the pp_on_AA eras
from Configuration.Eras.Modifier_pp_on_XeXe_2017_cff import pp_on_XeXe_2017
from Configuration.Eras.Modifier_pp_on_AA_2018_cff import pp_on_AA_2018
(pp_on_XeXe_2017 | pp_on_AA_2018).toModify(ALCARECOTkAlUpsilonMuMuHLT,
                                           eventSetupPathsKey='TkAlUpsilonMuMuHI'
                                           )
