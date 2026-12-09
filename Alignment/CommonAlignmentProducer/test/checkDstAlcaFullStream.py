"""Check the merged stream's dE/dx, trigger, beamspot and optional MC truth content."""
from __future__ import print_function

import argparse
import math
from DataFormats.FWLite import Events, Handle

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("input")
parser.add_argument("--process", default="RECO")
parser.add_argument("--mc", action="store_true")
args = parser.parse_args()

products = {
    "tracks": ("std::vector<reco::Track>", ("ALCARECOTkAlDstToD0Pi", "", args.process)),
    "candidates": ("std::vector<reco::VertexCompositeCandidate>",
                   ("ALCARECOTkAlDstToD0PiResonances", "", args.process)),
    "beamspot": ("reco::BeamSpot", "offlineBeamSpot"),
    "vertices": ("std::vector<reco::Vertex>", "offlinePrimaryVertices"),
    "hlt": ("edm::TriggerResults", ("TriggerResults", "", "HLT")),
    "triggerObjects": ("std::vector<pat::TriggerObjectStandAlone>", "slimmedPatTrigger"),
    "l1Algorithms": ("BXVector<GlobalAlgBlk>", "gtStage2Digis"),
    "l1Muons": ("BXVector<l1t::Muon>", ("gmtStage2Digis", "Muon")),
}
dedxNames = ("ALCARECOTkAlDstToD0PiDeDxHarmonic2",
             "ALCARECOTkAlDstToD0PiDeDxPixelHarmonic2",
             "ALCARECOTkAlDstToD0PiDeDxAllHarmonic2")
for name in dedxNames:
    products[name] = ("edm::ValueMap<float>", name)
if args.mc:
    products.update({
        "gen": ("std::vector<reco::GenParticle>", "prunedGenParticles"),
        "packedGen": ("std::vector<pat::PackedGenParticle>", "packedGenParticles"),
        "pileup": ("std::vector<PileupSummaryInfo>", "slimmedAddPileupInfo"),
        "simTracks": ("std::vector<SimTrack>", "prunedSimTruth"),
        "simVertices": ("std::vector<SimVertex>", "prunedSimTruth"),
        "simToGen": ("edm::Association<std::vector<reco::GenParticle> >", ("prunedSimTruth", "genParticle")),
    })
    for detector in ("PixelBarrel", "PixelEndcap", "TIB", "TID", "TOB", "TEC"):
        for tof in ("LowTof", "HighTof"):
            label = "TrackerHits" + detector + tof
            products[label] = ("std::vector<PSimHit>", ("prunedSimTruth", label))
handles = {name: Handle(kind) for name, (kind, label) in products.items()}
counts = dict(events=0, tracks=0, candidates=0, triggerObjects=0, genDstar=0, genD0=0,
              simTracks=0, simHits=0, dedxFinite=0)
for event in Events(args.input):
    for name, (kind, label) in products.items():
        event.getByLabel(label, handles[name])
        assert handles[name].isValid(), "Missing product: " + name
    tracks = handles["tracks"].product()
    candidates = handles["candidates"].product()
    assert len(tracks) > 0 and len(candidates) > 0
    productId = candidates[0].daughter(0).track().id()
    for name in dedxNames:
        values = handles[name].product()
        assert values.size() == len(tracks), "dE/dx map size mismatch: " + name
        assert values.contains(productId), "dE/dx map keyed on the wrong tracks: " + name
        for key in range(len(tracks)):
            value = values.get(productId, key)
            assert not math.isnan(value) and not math.isinf(value), "Invalid dE/dx projection: " + name
            counts["dedxFinite"] += 1
    assert handles["hlt"].product().size() > 0
    assert handles["l1Algorithms"].product().size() > 0
    counts["events"] += 1
    counts["tracks"] += len(tracks)
    counts["candidates"] += len(candidates)
    counts["triggerObjects"] += len(handles["triggerObjects"].product())
    if args.mc:
        gen = handles["gen"].product()
        nDstar = sum(abs(p.pdgId()) == 413 for p in gen)
        nD0 = sum(abs(p.pdgId()) == 421 for p in gen)
        assert nDstar > 0 and nD0 > 0
        counts["genDstar"] += nDstar
        counts["genD0"] += nD0
        counts["simTracks"] += len(handles["simTracks"].product())
        assert handles["simToGen"].product().size() == len(handles["simTracks"].product())
        counts["simHits"] += sum(len(handles[name].product()) for name in products if name.startswith("TrackerHits"))
assert counts["events"] > 0
print("D* full stream checks passed:", counts)
