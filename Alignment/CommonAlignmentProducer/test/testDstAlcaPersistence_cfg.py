import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing

options = VarParsing()
options.register("inputFiles", [], VarParsing.multiplicity.list,
                 VarParsing.varType.string, "Input EDM files; empty uses deterministic test decays")
options.register("outputFile", "dst_alca_persistence.root", VarParsing.multiplicity.singleton,
                 VarParsing.varType.string, "Output EDM file")
options.register("maxEvents", 3, VarParsing.multiplicity.singleton,
                 VarParsing.varType.int, "Maximum events")
options.register("inputTracks", "generalTracks", VarParsing.multiplicity.singleton,
                 VarParsing.varType.string, "Source tracks, optionally including the input process")
options.parseArguments()

process = cms.Process("DSTCHECK")
process.load("Configuration.Geometry.GeometryExtended2016_cff")
process.load("Geometry.TrackerGeometryBuilder.trackerParameters_cfi")
process.load("Geometry.TrackerNumberingBuilder.trackerTopology_cfi")
process.load("Alignment.CommonAlignmentProducer.ALCARECOTkAlDstToD0Pi_cff")
process.load("Alignment.CommonAlignmentProducer.ALCARECOTkAlDstToD0Pi_Output_cff")
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(options.maxEvents))
process.options = cms.untracked.PSet(wantSummary=cms.untracked.bool(True))

if options.inputFiles:
    process.source = cms.Source("PoolSource", fileNames=cms.untracked.vstring(options.inputFiles))
    sourceSequence = cms.Sequence()
else:
    process.source = cms.Source("EmptySource")
    process.generalTracks = cms.EDProducer("DstAlcaTestTracks")
    sourceSequence = cms.Sequence(process.generalTracks)

process.ALCARECOTkAlDstToD0Pi.src = cms.InputTag(options.inputTracks)
process.legacySelection = cms.EDFilter(
    "AlignmentTrackSelectorModule", **process.ALCARECOTkAlDstToD0Pi.parameters_())
process.pathALCARECOTkAlDstToD0Pi = cms.Path(
    sourceSequence + process.legacySelection + process.ALCARECOTkAlDstToD0Pi
    + process.ALCARECOTkAlDstToD0PiResonances)
process.output = cms.OutputModule(
    "PoolOutputModule", process.OutALCARECOTkAlDstToD0Pi,
    fileName=cms.untracked.string(options.outputFile))
process.output.outputCommands.append("keep *_legacySelection_*_DSTCHECK")
# A re-skim of an ALCARECO fixture must not retain the old track collection.
inputProcess = process.ALCARECOTkAlDstToD0Pi.src.getProcessName()
if inputProcess:
    process.output.outputCommands.append("drop *_*_*_" + inputProcess)
process.end = cms.EndPath(process.output)
