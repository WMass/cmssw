# Upsilon(1S,2S,3S) -> mu mu, pythia8 CP5, Upsilon pT bin Pt8to13: the fragment of McM
# SMP-RunIISummer20UL16GEN-00025 (/Upsilon_MultiResonanceFilter_Pt8to13-pythia8/RunIISummer20UL16*),
# unchanged (fetched from McM get_fragment on 2026-12-03).

import FWCore.ParameterSet.Config as cms

from Configuration.Generator.Pythia8CommonSettings_cfi import *
from Configuration.Generator.MCTunes2017.PythiaCP5Settings_cfi import *

_generator = cms.EDFilter("Pythia8GeneratorFilter",
                         pythiaPylistVerbosity = cms.untracked.int32(0),
                         filterEfficiency = cms.untracked.double(0.081),
                         pythiaHepMCVerbosity = cms.untracked.bool(False),
                         crossSection = cms.untracked.double(6.594e+05),
                         comEnergy = cms.double(13000.0),
                         maxEventsToPrint = cms.untracked.int32(0),
                         PythiaParameters = cms.PSet(
        pythia8CommonSettingsBlock,
        pythia8CP5SettingsBlock,
        processParameters = cms.vstring(
            'Bottomonium:all = on',
            # switch off non-upsilon states
            'Bottomonium:states(3PJ) =,',
            'Bottomonium:O(3PJ)[3P0(1)] =,',
            'Bottomonium:O(3PJ)[3S1(8)] =,',
            'Bottomonium:gg2bbbar(3PJ)[3PJ(1)]g =,',
            'Bottomonium:qg2bbbar(3PJ)[3PJ(1)]q =,',
            'Bottomonium:qqbar2bbbar(3PJ)[3PJ(1)]g =,',
            'Bottomonium:gg2bbbar(3PJ)[3S1(8)]g =,',
            'Bottomonium:qg2bbbar(3PJ)[3S1(8)]q =,',
            'Bottomonium:qqbar2bbbar(3PJ)[3S1(8)]g =,',
            #set Upsilon mass and width to pdg values and adjust range to be consistent (m0 +- 10*mWidth)
            '553:m0 = 9.4604',
            '553:mMin = 9.4598598',
            '553:mMax = 9.4609402',
            '553:mWidth = 0.00005402',
            '553:onMode = off',
            '553:onIfMatch = 13 -13',
            '100553:m0 = 10.0234',
            '100553:mMin = 10.0230802',
            '100553:mMax = 10.0237198',
            '100553:mWidth = 0.00003198',
            '100553:onMode = off',
            '100553:onIfMatch = 13 -13',
            '200553:m0 = 10.3551',
            '200553:mMin = 10.3548968',
            '200553:mMax = 10.3553032',
            '200553:mWidth = 0.00002032',
            '200553:onMode = off',
            '200553:onIfMatch = 13 -13',
            'PhaseSpace:pTHatMin = 0.',                  # be aware of this ckin(3) equivalent
            'TimeShower:QEDshowerByL = off',
            'TimeShower:QEDshowerByOther = off',
            'ParticleDecays:allowPhotonRadiation = off',
            ),
        parameterSets = cms.vstring('pythia8CommonSettings',
                                    'pythia8CP5Settings',
                                    'processParameters',
                                    )
        ),
	ExternalDecays = cms.PSet(
        Photospp = cms.untracked.PSet(
            parameterSets = cms.vstring("setExponentiation", "setInfraredCutOff", "setMeCorrectionWtForW", "setMeCorrectionWtForZ", "setMomentumConservationThreshold", "setPairEmission", "setPhotonEmission", "setStopAtCriticalError", "suppressAll", "forceBremForDecay"),
            setExponentiation = cms.bool(True),
            setMeCorrectionWtForW = cms.bool(True),
            setMeCorrectionWtForZ = cms.bool(True),
            setInfraredCutOff = cms.double(0.0000001),
            setMomentumConservationThreshold = cms.double(0.1),
            setPairEmission = cms.bool(True),
            setPhotonEmission = cms.bool(True),
            setStopAtCriticalError = cms.bool(False),
            # Use Photos only for W/Z/tau/quarkonia decays
            suppressAll = cms.bool(True),
            forceBremForDecay = cms.PSet(
                parameterSets = cms.vstring("Z", "Wp", "Wm", "tau", "atau", "jpsi", "upsilon1s", "upsilon2s", "upsilon3s"),
                Z = cms.vint32(0, 23),
                Wp = cms.vint32(0, 24),
                Wm = cms.vint32(0, -24),
                tau = cms.vint32(0, 15),
            	atau = cms.vint32(0, -15),
            	jpsi = cms.vint32(0, 443),
            	upsilon1s = cms.vint32(0, 553),
            	upsilon2s = cms.vint32(0, 100553),
            	upsilon3s = cms.vint32(0, 200553),
            ),
        ),
        parameterSets = cms.vstring("Photospp")
    )
)

from GeneratorInterface.Core.ExternalGeneratorFilter import ExternalGeneratorFilter
generator = ExternalGeneratorFilter(_generator)

# Next two muon filter are derived from muon reconstruction
mumugenfilter = cms.EDFilter("MCParticlePairFilter",
    Status = cms.untracked.vint32(1, 1),
    MinPt = cms.untracked.vdouble(2.6, 2.6),
    MinP = cms.untracked.vdouble(0., 0.),
    MaxEta = cms.untracked.vdouble(2.6, 2.6),
    MinEta = cms.untracked.vdouble(-2.6, -2.6),
    MinInvMass = cms.untracked.double(7.0),
    MaxInvMass = cms.untracked.double(14.0),
    ParticleCharge = cms.untracked.int32(-1),
    ParticleID1 = cms.untracked.vint32(13),
    ParticleID2 = cms.untracked.vint32(13)
)

oniafilterlow = cms.EDFilter("MCMultiParticleFilter",
    NumRequired = cms.int32(1),
    AcceptMore = cms.bool(True),
    Status = cms.vint32(2, 2, 2),
    EtaMax = cms.vdouble(1000.0, 1000.0, 1000.0),
    PtMin = cms.vdouble(8.0, 8.0, 8.0),
    ParticleID = cms.vint32(553, 100553, 200553)
)

oniafilterhigh = cms.EDFilter("MCMultiParticleFilter",
    NumRequired = cms.int32(1),
    AcceptMore = cms.bool(True),
    Status = cms.vint32(2, 2, 2),
    EtaMax = cms.vdouble(1000.0, 1000.0, 1000.0),
    PtMin = cms.vdouble(13.0, 13.0, 13.0),
    ParticleID = cms.vint32(553, 100553, 200553)
)

ProductionFilterSequence = cms.Sequence(generator*oniafilterlow*~oniafilterhigh*mumugenfilter)
