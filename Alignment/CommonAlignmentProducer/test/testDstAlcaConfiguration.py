import unittest
import copy
import FWCore.ParameterSet.Config as cms
from Alignment.CommonAlignmentProducer.DstToD0PiSelection_cff import synchronizeDstToD0PiSelection


_template = cms.Process("TEST")
_template.load("Alignment.CommonAlignmentProducer.ALCARECOTkAlDstToD0Pi_cff")


class DstAlcaConfigurationTest(unittest.TestCase):
    def setUp(self):
        self.process = copy.deepcopy(_template)

    def test_default_windows_and_saved_track_source(self):
        selector = self.process.ALCARECOTkAlDstToD0Pi
        cuts = selector.ThreeBodyDecaySelector
        candidate = self.process.ALCARECOTkAlDstToD0PiResonances
        self.assertEqual(selector.type_(), "AlignmentTrackSelectorWithIndexMapModule")
        self.assertEqual(candidate.src.getModuleLabel(), "ALCARECOTkAlDstToD0Pi")
        self.assertEqual(cuts.numberOfCandidates.value(), 0)
        self.assertEqual(list(selector.trackQualities), ["highPurity"])
        for low, high, expected in (
                ("minIntermediateMass", "maxIntermediateMass", (1.70, 2.03)),
                ("minMass", "maxMass", (1.83, 2.22)),
                ("minMassDifference", "maxMassDifference", (0.140, 0.180))):
            self.assertEqual((getattr(candidate, low).value(), getattr(candidate, high).value()), expected)
        for name in ("firstDaughterMass", "secondDaughterMass", "thirdDaughterMass",
                     "firstDaughterPtMin", "secondDaughterPtMin", "thirdDaughterPtMin"):
            self.assertEqual(getattr(candidate, name).value(), getattr(cuts, name).value())

    def test_customisation_keeps_scheduled_module_and_all_cuts_in_sync(self):
        candidate = self.process.ALCARECOTkAlDstToD0PiResonances
        cuts = self.process.ALCARECOTkAlDstToD0Pi.ThreeBodyDecaySelector
        updates = dict(minXMass=1.80, maxXMass=2.25, minIntermediateMass=1.60,
                       maxIntermediateMass=2.10, minMassDifference=0.139,
                       maxMassDifference=0.190, firstDaughterPtMin=1.2,
                       secondDaughterPtMin=1.3, thirdDaughterPtMin=0.4)
        for name, value in updates.items():
            setattr(cuts, name, value)
        synchronizeDstToD0PiSelection(self.process)
        self.assertIs(candidate, self.process.ALCARECOTkAlDstToD0PiResonances)
        for name, value in updates.items():
            candidateName = {"minXMass": "minMass", "maxXMass": "maxMass"}.get(name, name)
            self.assertEqual(getattr(candidate, candidateName).value(), value)

    def test_disabled_selection_switch_fails_explicitly(self):
        self.process.ALCARECOTkAlDstToD0Pi.ThreeBodyDecaySelector.applyMassDifferenceFilter = False
        with self.assertRaises(ValueError):
            synchronizeDstToD0PiSelection(self.process)

    def test_event_content_preserves_new_products(self):
        self.process.load("Alignment.CommonAlignmentProducer.ALCARECOTkAlDstToD0Pi_Output_cff")
        commands = list(self.process.OutALCARECOTkAlDstToD0Pi.outputCommands)
        for name in ("ALCARECOTkAlDstToD0Pi", "ALCARECOTkAlDstToD0PiResonances",
                     "ALCARECOTkAlDstToD0PiDeDxHarmonic2", "ALCARECOTkAlDstToD0PiDeDxPixelHarmonic2",
                     "ALCARECOTkAlDstToD0PiDeDxAllHarmonic2", "slimmedPatTrigger"):
            self.assertIn("keep *_" + name + "_*_*", commands)
        self.assertIn("keep recoBeamSpot_offlineBeamSpot_*_*", commands)


if __name__ == "__main__":
    unittest.main()
