"""Reopen the output after dropping source tracks; fail on broken references."""
from __future__ import print_function

import argparse
import os
import ROOT
from DataFormats.FWLite import Events, Handle

# Supply template definitions missing from the old PyROOT Ref dictionaries.
ROOT.gInterpreter.Declare('#include "DataFormats/Common/interface/DetSetVectorNew.h"\n'
                          '#include "DataFormats/SiStripCluster/interface/SiStripCluster.h"\n'
                          '#include "DataFormats/SiPixelCluster/interface/SiPixelCluster.h"\n')

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("input")
parser.add_argument("--synthetic", action="store_true")
parser.add_argument("--process", default="DSTCHECK")
parser.add_argument("--baseline", help="Legacy-selector output for event-acceptance closure")
args = parser.parse_args()
if not os.path.isfile(args.input):
    parser.error("Input file does not exist: " + args.input)

tracks = Handle("std::vector<reco::Track>")
legacy = Handle("std::vector<reco::Track>")
candidates = Handle("std::vector<reco::VertexCompositeCandidate>")
indices = Handle("edm::ValueMap<unsigned int>")
source = Handle("std::vector<reco::Track>")
counts = dict(events=0, tracks=0, candidates=0, positive=0, negative=0, hits=0, clusters=0)
eventIds = set()


def eventId(event):
    auxiliary = event.eventAuxiliary()
    return (auxiliary.run(), auxiliary.luminosityBlock(), auxiliary.event())


for event in Events(args.input):
    eventIds.add(eventId(event))
    event.getByLabel("generalTracks", source)
    assert not source.isValid(), "Source tracks were not dropped"
    event.getByLabel(("ALCARECOTkAlDstToD0Pi", "", args.process), tracks)
    event.getByLabel(("legacySelection", "", args.process), legacy)
    event.getByLabel(("ALCARECOTkAlDstToD0PiResonances", "", args.process), candidates)
    event.getByLabel(("ALCARECOTkAlDstToD0Pi", "originalIndex", args.process), indices)
    assert tracks.isValid() and candidates.isValid() and indices.isValid()
    def fingerprint(collection):
        return sorted((t.px(), t.py(), t.pz(), t.charge()) for t in collection)
    assert legacy.isValid()
    assert fingerprint(tracks.product()) == fingerprint(legacy.product()), "Selection differs from legacy module"
    assert len(candidates.product()) > 0
    assert indices.product().size() == len(tracks.product())
    if args.synthetic:
        assert len(tracks.product()) == 6, "Basic quality/pt cuts changed"
    for track in tracks.product():
        assert track.extra().isNonnull() and track.extra().isAvailable()
        nHits = track.recHitsSize()
        assert nHits > 0
        for index in range(nHits):
            hit = track.recHit(index)
            assert hit.isNonnull() and hit.isAvailable()
            rechit = hit.get()
            if rechit.isValid() and rechit.geographicalId().det() == 1:
                if hasattr(rechit, "monoHit"):
                    clusterRefs = [rechit.monoHit().cluster(), rechit.stereoHit().cluster()]
                else:
                    clusterRefs = [rechit.cluster()]
                for cluster in clusterRefs:
                    assert cluster.isNonnull() and cluster.isAvailable()
                    value = cluster.get()
                    size = len(value.amplitudes()) if hasattr(value, "amplitudes") else value.size()
                    assert size > 0
                    counts["clusters"] += 1
        counts["hits"] += nHits
    usedKeys = set()
    sourceKeys = set()
    for candidate in candidates.product():
        assert candidate.numberOfDaughters() == 3
        daughters = [candidate.daughter(i) for i in range(3)]
        refs = [daughter.track() for daughter in daughters]
        assert all(ref.isNonnull() and ref.isAvailable() for ref in refs)
        assert len(set(ref.key() for ref in refs)) == 3
        for ref, daughter in zip(refs, daughters):
            assert indices.product().contains(ref.id()), "Daughter does not refer to the saved tracks"
            assert ref.get().charge() == daughter.charge()
            # Track momenta are stored as Double32_t; allow only float rounding.
            tolerance = 4.*2.**-23 * max(1., ref.get().pt())
            assert abs(ref.get().pt() - daughter.pt()) < tolerance
            usedKeys.add(ref.key())
            sourceKeys.add(indices.product().get(ref.id(), ref.key()))
        assert daughters[0].charge() == -daughters[1].charge()
        assert daughters[1].charge() == daughters[2].charge()
        charge = sum(daughter.charge() for daughter in daughters)
        assert candidate.charge() == charge
        assert candidate.pdgId() == 413*charge
        assert daughters[0].pdgId() == 321*daughters[0].charge()
        assert daughters[1].pdgId() == 211*daughters[1].charge()
        assert daughters[2].pdgId() == 211*daughters[2].charge()
        d0mass = (daughters[0].p4() + daughters[1].p4()).mass()
        assert 1.70 < d0mass < 2.03
        assert 1.83 < candidate.mass() < 2.22
        assert 0.140 < candidate.mass() - d0mass < 0.180
        counts["positive" if charge > 0 else "negative"] += 1
    assert usedKeys == set(range(len(tracks.product()))), "Selected tracks not covered by candidates"
    assert len(sourceKeys) == len(tracks.product()), "Duplicate source tracks were saved"
    counts["events"] += 1
    counts["tracks"] += len(tracks.product())
    counts["candidates"] += len(candidates.product())

assert counts["events"] > 0
assert len(eventIds) == counts["events"], "Duplicate event IDs"
if args.baseline:
    baselineIds = [eventId(event) for event in Events(args.baseline)]
    assert len(set(baselineIds)) == len(baselineIds), "Duplicate baseline event IDs"
    assert eventIds == set(baselineIds), "Event acceptance differs from the legacy selector"
if args.synthetic:
    assert counts["positive"] > 0 and counts["negative"] > 0
print("D* ALCARECO persistence checks passed:", counts)
