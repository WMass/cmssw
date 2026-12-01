"""RAW-to-ALCARECO wrapper using the shared D* selection and event content."""
import os
import FWCore.ParameterSet.Config as cms
from Alignment.CommonAlignmentProducer.DstToD0PiSelection_cff import synchronizeDstToD0PiSelection

_directory = os.path.join(os.environ["CMSSW_BASE"], "src", "Alignment", "CommonAlignmentProducer", "test")
execfile(os.path.join(_directory, "recoskim_Run2016G_SingleMuon_Dst.py"))

process = synchronizeDstToD0PiSelection(process)
process.maxEvents.input = -1
process.schedule = cms.Schedule(
    process.raw2digi_step, process.L1Reco_step, process.reconstruction_step,
    process.pathALCARECOTkAlDstToD0Pi, process.ALCARECOStreamTkAlDstToD0PiOutPath)
