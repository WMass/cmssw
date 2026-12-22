#include <array>
#include <memory>
#include <string>
#include <vector>

#include "DataFormats/BeamSpot/interface/BeamSpot.h"
#include "DataFormats/Common/interface/ValueMap.h"
#include "DataFormats/PatCandidates/interface/Muon.h"
#include "DataFormats/TrackReco/interface/Track.h"
#include "DataFormats/VertexReco/interface/Vertex.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/Framework/interface/global/EDProducer.h"
#include "FWCore/ParameterSet/interface/ConfigurationDescriptions.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/ParameterSet/interface/ParameterSetDescription.h"
#include "FWCore/Utilities/interface/InputTag.h"

namespace {
  const reco::Track* trackForIP(const reco::Track& track) { return &track; }
  const reco::Track* trackForIP(const pat::Muon& muon) {
    const auto ref = muon.muonBestTrack();
    return ref.isNonnull() && ref.isAvailable() ? ref.get() : nullptr;
  }
}  // namespace

// Key maps to the unfiltered input so the table's own cut determines the
// rows. In particular, do not index generalTracks by a TrackExtra key.
template <typename T>
class TnPImpactParameterProducer : public edm::global::EDProducer<> {
public:
  explicit TnPImpactParameterProducer(const edm::ParameterSet& cfg)
      : src_(consumes<std::vector<T>>(cfg.getParameter<edm::InputTag>("src"))),
        vertices_(consumes<reco::VertexCollection>(cfg.getParameter<edm::InputTag>("vertices"))),
        beamSpot_(consumes<reco::BeamSpot>(cfg.getParameter<edm::InputTag>("beamSpot"))) {
    for (const auto& name : names_)
      produces<edm::ValueMap<float>>(name);
  }

  static void fillDescriptions(edm::ConfigurationDescriptions& descriptions) {
    edm::ParameterSetDescription desc;
    desc.add<edm::InputTag>("src");
    desc.add<edm::InputTag>("vertices", edm::InputTag("offlineSlimmedPrimaryVertices"));
    desc.add<edm::InputTag>("beamSpot", edm::InputTag("offlineBeamSpot"));
    descriptions.addWithDefaultLabel(desc);
  }

  void produce(edm::StreamID, edm::Event& event, const edm::EventSetup&) const override {
    const auto src = event.getHandle(src_);
    const auto& vertices = event.get(vertices_);
    const auto& bs = event.get(beamSpot_);
    std::array<std::vector<float>, 4> columns;
    for (auto& column : columns)
      column.assign(src->size(), -999.f);
    for (size_t i = 0; i < src->size(); ++i) {
      const auto* track = trackForIP((*src)[i]);
      if (!track || !(track->pt() > 0.))
        continue;
      if (!vertices.empty()) {
        const auto& pv = vertices.front().position();
        columns[0][i] = track->dxy(pv);
        columns[1][i] = track->dz(pv);
      }
      // dxy(BeamSpot) uses the beam line at track vz. For dz use the
      // nominal 3D beam spot, not a point whose z equals the track vz.
      columns[2][i] = track->dxy(bs);
      columns[3][i] = track->dz(bs.position());
    }
    for (size_t i = 0; i < columns.size(); ++i) {
      auto out = std::make_unique<edm::ValueMap<float>>();
      edm::ValueMap<float>::Filler filler(*out);
      filler.insert(src, columns[i].begin(), columns[i].end());
      filler.fill();
      event.put(std::move(out), names_[i]);
    }
  }

private:
  static constexpr std::array<const char*, 4> names_{"dxyPV", "dzPV", "dxyBS", "dzBS"};
  const edm::EDGetTokenT<std::vector<T>> src_;
  const edm::EDGetTokenT<reco::VertexCollection> vertices_;
  const edm::EDGetTokenT<reco::BeamSpot> beamSpot_;
};

using TnPTrackImpactParameterProducer = TnPImpactParameterProducer<reco::Track>;
using TnPMuonImpactParameterProducer = TnPImpactParameterProducer<pat::Muon>;
DEFINE_FWK_MODULE(TnPTrackImpactParameterProducer);
DEFINE_FWK_MODULE(TnPMuonImpactParameterProducer);
