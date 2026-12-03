# Auto generated configuration file
# using: 
# Revision: 1.19 
# Source: /local/reps/CMSSW/CMSSW/Configuration/Applications/python/ConfigBuilder.py,v 
# with command line options: Configuration/GenProduction/python/Upsilon_MultiResonanceFilter_Pt8to13_TuneCP5_13TeV_pythia8_cfi.py --python_filename UpsilonMultiResonance_TuneCP5_Pt8to13_GENSIM_cfg.py --eventcontent RAWSIM --datatier GEN-SIM --fileout file:UpsilonMultiResonance_TuneCP5_GENSIM.root --conditions 106X_mcRun2_asymptotic_v13 --beamspot Realistic25ns13TeV2016Collision --customise_commands process.g4SimHits.MagneticField.ConfGlobalMFM.OCMS.StepperParam.DeltaOneStep = 1e-5\nprocess.g4SimHits.MagneticField.ConfGlobalMFM.OCMS.StepperParam.DeltaIntersection = 1e-6 --step GEN,SIM --geometry DB:Extended --era Run2_2016 --runUnscheduled --mc -n 1000 --no_exec
import FWCore.ParameterSet.Config as cms
from GeneratorInterface.Core.ExternalGeneratorFilter import ExternalGeneratorFilter


from Configuration.Eras.Era_Run2_2016_cff import Run2_2016

process = cms.Process('SIM',Run2_2016)

# import of standard configurations
process.load('Configuration.StandardSequences.Services_cff')
process.load('SimGeneral.HepPDTESSource.pythiapdt_cfi')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.load('Configuration.EventContent.EventContent_cff')
process.load('SimGeneral.MixingModule.mixNoPU_cfi')
process.load('Configuration.StandardSequences.GeometryRecoDB_cff')
process.load('Configuration.StandardSequences.GeometrySimDB_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.Generator_cff')
process.load('IOMC.EventVertexGenerators.VtxSmearedRealistic25ns13TeV2016Collision_cfi')
process.load('GeneratorInterface.Core.genFilterSummary_cff')
process.load('Configuration.StandardSequences.SimIdeal_cff')
process.load('Configuration.StandardSequences.EndOfProcess_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')

process.maxEvents = cms.untracked.PSet(
    input = cms.untracked.int32(1000)
)

# Input source
process.source = cms.Source("EmptySource")

process.options = cms.untracked.PSet(

)

# Production Info
process.configurationMetadata = cms.untracked.PSet(
    annotation = cms.untracked.string('Configuration/GenProduction/python/Upsilon_MultiResonanceFilter_Pt8to13_TuneCP5_13TeV_pythia8_cfi.py nevts:1000'),
    name = cms.untracked.string('Applications'),
    version = cms.untracked.string('$Revision: 1.19 $')
)

# Output definition

process.RAWSIMoutput = cms.OutputModule("PoolOutputModule",
    SelectEvents = cms.untracked.PSet(
        SelectEvents = cms.vstring('generation_step')
    ),
    compressionAlgorithm = cms.untracked.string('LZMA'),
    compressionLevel = cms.untracked.int32(1),
    dataset = cms.untracked.PSet(
        dataTier = cms.untracked.string('GEN-SIM'),
        filterName = cms.untracked.string('')
    ),
    eventAutoFlushCompressedSize = cms.untracked.int32(20971520),
    fileName = cms.untracked.string('file:UpsilonMultiResonance_TuneCP5_GENSIM.root'),
    outputCommands = process.RAWSIMEventContent.outputCommands,
    splitLevel = cms.untracked.int32(0)
)

# Additional output definition

# Other statements
process.XMLFromDBSource.label = cms.string("Extended")
process.genstepfilter.triggerConditions=cms.vstring("generation_step")
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, '106X_mcRun2_asymptotic_v13', '')

process.oniafilterlow = cms.EDFilter("MCMultiParticleFilter",
    AcceptMore = cms.bool(True),
    EtaMax = cms.vdouble(1000.0, 1000.0, 1000.0),
    NumRequired = cms.int32(1),
    ParticleID = cms.vint32(553, 100553, 200553),
    PtMin = cms.vdouble(8.0, 8.0, 8.0),
    Status = cms.vint32(2, 2, 2)
)


process.oniafilterhigh = cms.EDFilter("MCMultiParticleFilter",
    AcceptMore = cms.bool(True),
    EtaMax = cms.vdouble(1000.0, 1000.0, 1000.0),
    NumRequired = cms.int32(1),
    ParticleID = cms.vint32(553, 100553, 200553),
    PtMin = cms.vdouble(13.0, 13.0, 13.0),
    Status = cms.vint32(2, 2, 2)
)


process.generator = ExternalGeneratorFilter(
    cms.EDFilter("Pythia8GeneratorFilter",
        ExternalDecays = cms.PSet(
            Photospp = cms.untracked.PSet(
                forceBremForDecay = cms.PSet(
                    Wm = cms.vint32(0, -24),
                    Wp = cms.vint32(0, 24),
                    Z = cms.vint32(0, 23),
                    atau = cms.vint32(0, -15),
                    jpsi = cms.vint32(0, 443),
                    parameterSets = cms.vstring(
                        'Z', 
                        'Wp', 
                        'Wm', 
                        'tau', 
                        'atau', 
                        'jpsi', 
                        'upsilon1s', 
                        'upsilon2s', 
                        'upsilon3s'
                    ),
                    tau = cms.vint32(0, 15),
                    upsilon1s = cms.vint32(0, 553),
                    upsilon2s = cms.vint32(0, 100553),
                    upsilon3s = cms.vint32(0, 200553)
                ),
                parameterSets = cms.vstring(
                    'setExponentiation', 
                    'setInfraredCutOff', 
                    'setMeCorrectionWtForW', 
                    'setMeCorrectionWtForZ', 
                    'setMomentumConservationThreshold', 
                    'setPairEmission', 
                    'setPhotonEmission', 
                    'setStopAtCriticalError', 
                    'suppressAll', 
                    'forceBremForDecay'
                ),
                setExponentiation = cms.bool(True),
                setInfraredCutOff = cms.double(1e-07),
                setMeCorrectionWtForW = cms.bool(True),
                setMeCorrectionWtForZ = cms.bool(True),
                setMomentumConservationThreshold = cms.double(0.1),
                setPairEmission = cms.bool(True),
                setPhotonEmission = cms.bool(True),
                setStopAtCriticalError = cms.bool(False),
                suppressAll = cms.bool(True)
            ),
            parameterSets = cms.vstring('Photospp')
        ),
        PythiaParameters = cms.PSet(
            parameterSets = cms.vstring(
                'pythia8CommonSettings', 
                'pythia8CP5Settings', 
                'processParameters'
            ),
            processParameters = cms.vstring(
                'Bottomonium:all = on', 
                'Bottomonium:states(3PJ) =,', 
                'Bottomonium:O(3PJ)[3P0(1)] =,', 
                'Bottomonium:O(3PJ)[3S1(8)] =,', 
                'Bottomonium:gg2bbbar(3PJ)[3PJ(1)]g =,', 
                'Bottomonium:qg2bbbar(3PJ)[3PJ(1)]q =,', 
                'Bottomonium:qqbar2bbbar(3PJ)[3PJ(1)]g =,', 
                'Bottomonium:gg2bbbar(3PJ)[3S1(8)]g =,', 
                'Bottomonium:qg2bbbar(3PJ)[3S1(8)]q =,', 
                'Bottomonium:qqbar2bbbar(3PJ)[3S1(8)]g =,', 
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
                'PhaseSpace:pTHatMin = 0.', 
                'TimeShower:QEDshowerByL = off', 
                'TimeShower:QEDshowerByOther = off', 
                'ParticleDecays:allowPhotonRadiation = off'
            ),
            pythia8CP5Settings = cms.vstring(
                'Tune:pp 14', 
                'Tune:ee 7', 
                'MultipartonInteractions:ecmPow=0.03344', 
                'MultipartonInteractions:bProfile=2', 
                'MultipartonInteractions:pT0Ref=1.41', 
                'MultipartonInteractions:coreRadius=0.7634', 
                'MultipartonInteractions:coreFraction=0.63', 
                'ColourReconnection:range=5.176', 
                'SigmaTotal:zeroAXB=off', 
                'SpaceShower:alphaSorder=2', 
                'SpaceShower:alphaSvalue=0.118', 
                'SigmaProcess:alphaSvalue=0.118', 
                'SigmaProcess:alphaSorder=2', 
                'MultipartonInteractions:alphaSvalue=0.118', 
                'MultipartonInteractions:alphaSorder=2', 
                'TimeShower:alphaSorder=2', 
                'TimeShower:alphaSvalue=0.118', 
                'SigmaTotal:mode = 0', 
                'SigmaTotal:sigmaEl = 21.89', 
                'SigmaTotal:sigmaTot = 100.309', 
                'PDF:pSet=LHAPDF6:NNPDF31_nnlo_as_0118'
            ),
            pythia8CommonSettings = cms.vstring(
                'Tune:preferLHAPDF = 2', 
                'Main:timesAllowErrors = 10000', 
                'Check:epTolErr = 0.01', 
                'Beams:setProductionScalesFromLHEF = off', 
                'SLHA:keepSM = on', 
                'SLHA:minMassSM = 1000.', 
                'ParticleDecays:limitTau0 = on', 
                'ParticleDecays:tau0Max = 10', 
                'ParticleDecays:allowPhotonRadiation = on'
            )
        ),
        comEnergy = cms.double(13000.0),
        crossSection = cms.untracked.double(659400.0),
        filterEfficiency = cms.untracked.double(0.081),
        maxEventsToPrint = cms.untracked.int32(0),
        pythiaHepMCVerbosity = cms.untracked.bool(False),
        pythiaPylistVerbosity = cms.untracked.int32(0)
    )
    ,
    cms.untracked.bool(False)
)


process.mumugenfilter = cms.EDFilter("MCParticlePairFilter",
    MaxEta = cms.untracked.vdouble(2.6, 2.6),
    MaxInvMass = cms.untracked.double(14.0),
    MinEta = cms.untracked.vdouble(-2.6, -2.6),
    MinInvMass = cms.untracked.double(7.0),
    MinP = cms.untracked.vdouble(0.0, 0.0),
    MinPt = cms.untracked.vdouble(2.6, 2.6),
    ParticleCharge = cms.untracked.int32(-1),
    ParticleID1 = cms.untracked.vint32(13),
    ParticleID2 = cms.untracked.vint32(13),
    Status = cms.untracked.vint32(1, 1)
)


process.ProductionFilterSequence = cms.Sequence(process.generator+process.oniafilterlow+~process.oniafilterhigh+process.mumugenfilter)

# Path and EndPath definitions
process.generation_step = cms.Path(process.pgen)
process.simulation_step = cms.Path(process.psim)
process.genfiltersummary_step = cms.EndPath(process.genFilterSummary)
process.endjob_step = cms.EndPath(process.endOfProcess)
process.RAWSIMoutput_step = cms.EndPath(process.RAWSIMoutput)

# Schedule definition
process.schedule = cms.Schedule(process.generation_step,process.genfiltersummary_step,process.simulation_step,process.endjob_step,process.RAWSIMoutput_step)
from PhysicsTools.PatAlgos.tools.helpers import associatePatAlgosToolsTask
associatePatAlgosToolsTask(process)
# filter all path with the production filter sequence
for path in process.paths:
	getattr(process,path).insert(0, process.ProductionFilterSequence)

#do not add changes to your config after this point (unless you know what you are doing)
from FWCore.ParameterSet.Utilities import convertToUnscheduled
process=convertToUnscheduled(process)


# Customisation from command line

process.g4SimHits.MagneticField.ConfGlobalMFM.OCMS.StepperParam.DeltaOneStep = 1e-5
process.g4SimHits.MagneticField.ConfGlobalMFM.OCMS.StepperParam.DeltaIntersection = 1e-6
# Add early deletion of temporary data products to reduce peak memory need
from Configuration.StandardSequences.earlyDeleteSettings_cff import customiseEarlyDelete
process = customiseEarlyDelete(process)
# End adding early deletion
