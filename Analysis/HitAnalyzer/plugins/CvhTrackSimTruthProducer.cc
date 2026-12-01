// Geant4 truth of the generator particle matched to each track by a CVH refit (the ideal-geometry
// match cvhIdealGenMatch in the gun AlCaReco NanoAOD), as ValueMaps keyed to the tracks:
//   - the SimTrack of that particle (found, pdgId, momentum);
//   - every SimVertex whose parent is that SimTrack and whose processType is a decay (201) or
//     hadronic (100-199: hadElastic 111, hadInelastic 121, capture 131, ...): type, x, y, z, t
//     and number of daughters; the other (electromagnetic) vertices are only counted;
//   - flags: a decay / hadronic vertex closer to the origin than the outermost valid hit the
//     refit used, in s = sqrt(R^2 + z^2) (-1 when the refit has no last hit).
// The chain is track -> finalGenParticles row (match) -> genParticles (pruner association) ->
// HepMC barcode (genParticles vector<int>) -> SimTrack::genpartIndex().

#include <cmath>
#include <memory>
#include <unordered_map>
#include <vector>

#include "DataFormats/Common/interface/Association.h"
#include "DataFormats/Common/interface/ValueMap.h"
#include "DataFormats/Common/interface/View.h"
#include "DataFormats/HepMCCandidate/interface/GenParticle.h"
#include "DataFormats/TrackReco/interface/Track.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/Framework/interface/global/EDProducer.h"
#include "FWCore/ParameterSet/interface/ConfigurationDescriptions.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/ParameterSet/interface/ParameterSetDescription.h"
#include "SimDataFormats/Track/interface/SimTrackContainer.h"
#include "SimDataFormats/Vertex/interface/SimVertexContainer.h"

class CvhTrackSimTruthProducer : public edm::global::EDProducer<> {
public:
  explicit CvhTrackSimTruthProducer(const edm::ParameterSet& cfg)
      : srcToken_(consumes<edm::View<reco::Track>>(cfg.getParameter<edm::InputTag>("src"))),
        matchToken_(consumes<edm::ValueMap<int>>(cfg.getParameter<edm::InputTag>("genMatch"))),
        prunedToken_(consumes<reco::GenParticleCollection>(cfg.getParameter<edm::InputTag>("pruned"))),
        prunedAssocToken_(consumes<edm::Association<reco::GenParticleCollection>>(cfg.getParameter<edm::InputTag>("pruned"))),
        genToken_(consumes<reco::GenParticleCollection>(cfg.getParameter<edm::InputTag>("genParticles"))),
        barcodeToken_(consumes<std::vector<int>>(cfg.getParameter<edm::InputTag>("genParticles"))),
        simTrackToken_(consumes<edm::SimTrackContainer>(cfg.getParameter<edm::InputTag>("simTracks"))),
        simVertexToken_(consumes<edm::SimVertexContainer>(cfg.getParameter<edm::InputTag>("simVertices"))),
        lastHitRToken_(consumes<edm::ValueMap<float>>(cfg.getParameter<edm::InputTag>("lastHitR"))),
        lastHitZToken_(consumes<edm::ValueMap<float>>(cfg.getParameter<edm::InputTag>("lastHitZ"))) {
    produces<edm::ValueMap<int>>("found");
    produces<edm::ValueMap<int>>("pdgId");
    produces<edm::ValueMap<float>>("p");
    produces<edm::ValueMap<int>>("nOtherVtx");
    produces<edm::ValueMap<int>>("decayBeforeLast");
    produces<edm::ValueMap<int>>("hadBeforeLast");
    produces<edm::ValueMap<std::vector<int>>>("vtxProcType");
    produces<edm::ValueMap<std::vector<int>>>("vtxNDau");
    produces<edm::ValueMap<std::vector<float>>>("vtxX");
    produces<edm::ValueMap<std::vector<float>>>("vtxY");
    produces<edm::ValueMap<std::vector<float>>>("vtxZ");
    produces<edm::ValueMap<std::vector<float>>>("vtxT");
  }

  static void fillDescriptions(edm::ConfigurationDescriptions& descriptions) {
    edm::ParameterSetDescription desc;
    desc.add<edm::InputTag>("src", edm::InputTag("genMatchedTracks"))->setComment("tracks the match and the refit are keyed to");
    desc.add<edm::InputTag>("genMatch", edm::InputTag("cvhIdealGenMatch"))->setComment("ValueMap<int>: row in 'pruned' (-1 = none)");
    desc.add<edm::InputTag>("pruned", edm::InputTag("finalGenParticles"))->setComment("GenParticlePruner output and its association from genParticles");
    desc.add<edm::InputTag>("genParticles", edm::InputTag("genParticles"))->setComment("the GenParticles and their HepMC barcodes (vector<int>)");
    desc.add<edm::InputTag>("simTracks", edm::InputTag("g4SimHits"));
    desc.add<edm::InputTag>("simVertices", edm::InputTag("g4SimHits"));
    desc.add<edm::InputTag>("lastHitR", edm::InputTag("trackrefitideal", "lastHitR"));
    desc.add<edm::InputTag>("lastHitZ", edm::InputTag("trackrefitideal", "lastHitZ"));
    descriptions.add("cvhTrackSimTruth", desc);
  }

  void produce(edm::StreamID, edm::Event& iEvent, const edm::EventSetup&) const override {
    const auto tracks = iEvent.getHandle(srcToken_);
    const auto& match = iEvent.get(matchToken_);
    const auto pruned = iEvent.getHandle(prunedToken_);
    const auto& prunedAssoc = iEvent.get(prunedAssocToken_);
    const auto gen = iEvent.getHandle(genToken_);
    const auto& barcodes = iEvent.get(barcodeToken_);
    const auto& simTracks = iEvent.get(simTrackToken_);
    const auto& simVertices = iEvent.get(simVertexToken_);
    const auto& lastHitR = iEvent.get(lastHitRToken_);
    const auto& lastHitZ = iEvent.get(lastHitZToken_);

    // pruned row -> genParticles row (the pruner keeps the association from the originals)
    std::unordered_map<unsigned int, unsigned int> prunedToGen;
    for (unsigned int ig = 0; ig < gen->size(); ++ig) {
      const auto ref = prunedAssoc[reco::GenParticleRef(gen, ig)];
      if (ref.isNonnull() && ref.id() == pruned.id())
        prunedToGen.emplace(ref.key(), ig);
    }

    const size_t n = tracks->size();
    std::vector<int> found(n, 0), pdgId(n, 0), nOther(n, 0), decayBefore(n, -1), hadBefore(n, -1);
    std::vector<float> p(n, -99.f);
    std::vector<std::vector<int>> vType(n), vNDau(n);
    std::vector<std::vector<float>> vX(n), vY(n), vZ(n), vT(n);

    for (size_t it = 0; it < n; ++it) {
      const auto tref = tracks->refAt(it);
      const float rLast = lastHitR[tref], zLast = lastHitZ[tref];
      const bool haveLast = rLast >= 0.f;
      const double sLast = haveLast ? std::hypot(double(rLast), double(zLast)) : -1.;
      if (haveLast) {
        decayBefore[it] = 0;
        hadBefore[it] = 0;
      }
      const int row = match[tref];
      if (row < 0)
        continue;
      const auto ig = prunedToGen.find(static_cast<unsigned int>(row));
      if (ig == prunedToGen.end() || ig->second >= barcodes.size())
        continue;
      const int barcode = barcodes[ig->second];
      int simTrackId = -1;
      for (const auto& st : simTracks) {
        if (st.genpartIndex() == barcode) {
          simTrackId = static_cast<int>(st.trackId());
          found[it] = 1;
          pdgId[it] = st.type();
          p[it] = st.momentum().P();
          break;
        }
      }
      if (simTrackId < 0)
        continue;
      for (unsigned int iv = 0; iv < simVertices.size(); ++iv) {
        const auto& sv = simVertices[iv];
        if (sv.noParent() || static_cast<int>(sv.parentIndex()) != simTrackId)
          continue;
        const int type = static_cast<int>(sv.processType());
        const bool isDecay = type == 201, isHad = type >= 100 && type < 200;
        if (!isDecay && !isHad) {
          ++nOther[it];
          continue;
        }
        int ndau = 0;
        for (const auto& st : simTracks)
          ndau += (!st.noVertex() && st.vertIndex() == static_cast<int>(iv));
        const auto& pos = sv.position();
        vType[it].push_back(type);
        vNDau[it].push_back(ndau);
        vX[it].push_back(pos.x());
        vY[it].push_back(pos.y());
        vZ[it].push_back(pos.z());
        vT[it].push_back(pos.t());
        if (haveLast && std::hypot(std::hypot(pos.x(), pos.y()), pos.z()) < sLast)
          (isDecay ? decayBefore[it] : hadBefore[it]) = 1;
      }
    }

    put(iEvent, tracks, found, "found");
    put(iEvent, tracks, pdgId, "pdgId");
    put(iEvent, tracks, p, "p");
    put(iEvent, tracks, nOther, "nOtherVtx");
    put(iEvent, tracks, decayBefore, "decayBeforeLast");
    put(iEvent, tracks, hadBefore, "hadBeforeLast");
    put(iEvent, tracks, vType, "vtxProcType");
    put(iEvent, tracks, vNDau, "vtxNDau");
    put(iEvent, tracks, vX, "vtxX");
    put(iEvent, tracks, vY, "vtxY");
    put(iEvent, tracks, vZ, "vtxZ");
    put(iEvent, tracks, vT, "vtxT");
  }

private:
  template <typename T>
  static void put(edm::Event& iEvent, const edm::Handle<edm::View<reco::Track>>& tracks, std::vector<T>& values,
                  const char* label) {
    auto out = std::make_unique<edm::ValueMap<T>>();
    typename edm::ValueMap<T>::Filler filler(*out);
    filler.insert(tracks, std::make_move_iterator(values.begin()), std::make_move_iterator(values.end()));
    filler.fill();
    iEvent.put(std::move(out), label);
  }

  const edm::EDGetTokenT<edm::View<reco::Track>> srcToken_;
  const edm::EDGetTokenT<edm::ValueMap<int>> matchToken_;
  const edm::EDGetTokenT<reco::GenParticleCollection> prunedToken_;
  const edm::EDGetTokenT<edm::Association<reco::GenParticleCollection>> prunedAssocToken_;
  const edm::EDGetTokenT<reco::GenParticleCollection> genToken_;
  const edm::EDGetTokenT<std::vector<int>> barcodeToken_;
  const edm::EDGetTokenT<edm::SimTrackContainer> simTrackToken_;
  const edm::EDGetTokenT<edm::SimVertexContainer> simVertexToken_;
  const edm::EDGetTokenT<edm::ValueMap<float>> lastHitRToken_, lastHitZToken_;
};

DEFINE_FWK_MODULE(CvhTrackSimTruthProducer);
