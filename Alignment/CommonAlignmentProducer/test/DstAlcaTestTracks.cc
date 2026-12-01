#include <cmath>
#include <memory>

#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/Framework/interface/global/EDProducer.h"
#include "DataFormats/TrackReco/interface/Track.h"
#include "DataFormats/TrackReco/interface/TrackFwd.h"
#include "DataFormats/TrackReco/interface/TrackExtra.h"
#include "DataFormats/TrackReco/interface/TrackExtraFwd.h"
#include "DataFormats/TrackingRecHit/interface/InvalidTrackingRecHit.h"
#include "TLorentzVector.h"

// Deterministic D*+ and D*- decays, plus tracks rejected by the basic cuts.
class DstAlcaTestTracks : public edm::global::EDProducer<> {
public:
  explicit DstAlcaTestTracks(const edm::ParameterSet&) {
    produces<reco::TrackCollection>();
    produces<reco::TrackExtraCollection>();
    produces<TrackingRecHitCollection>();
  }

  void produce(edm::StreamID, edm::Event& event, const edm::EventSetup&) const override {
    auto tracks = std::make_unique<reco::TrackCollection>();
    auto extras = std::make_unique<reco::TrackExtraCollection>();
    auto hits = std::make_unique<TrackingRecHitCollection>();
    const auto extraRef = event.getRefBeforePut<reco::TrackExtraCollection>();
    const auto hitRef = event.getRefBeforePut<TrackingRecHitCollection>();
    reco::Track::CovarianceMatrix covariance;
    for (unsigned int i = 0; i < 5; ++i) covariance(i, i) = 1.e-5;

    auto addTrack = [&](const TLorentzVector& p4, int charge, bool highPurity) {
      const size_t index = tracks->size();
      tracks->emplace_back(1., 10., reco::Track::Point(0., 0., 0.),
                           reco::Track::Vector(p4.Px(), p4.Py(), p4.Pz()), charge, covariance);
      if (highPurity) tracks->back().setQuality(reco::Track::highPurity);
      tracks->back().setExtra(reco::TrackExtraRef(extraRef, index));
      extras->emplace_back();
      extras->back().setHits(hitRef, index, 1);
      hits->push_back(new InvalidTrackingRecHit());
    };

    const double md = 1.86483, ms = 2.01026, mk = 0.493677, mp = 0.139570;
    const double pd = std::sqrt((ms*ms - (md+mp)*(md+mp)) *
                                (ms*ms - (md-mp)*(md-mp))) / (2.*ms);
    const double pk = std::sqrt((md*md - (mk+mp)*(mk+mp)) *
                                (md*md - (mk-mp)*(mk-mp))) / (2.*md);
    for (int charge : {-1, 1}) {
      TLorentzVector d0(0., 0., pd, std::sqrt(pd*pd + md*md));
      TLorentzVector soft(0., 0., -pd, std::sqrt(pd*pd + mp*mp));
      TLorentzVector kaon(0., pk, 0., std::sqrt(pk*pk + mk*mk));
      TLorentzVector pion(0., -pk, 0., std::sqrt(pk*pk + mp*mp));
      kaon.Boost(d0.BoostVector());
      pion.Boost(d0.BoostVector());
      for (auto p4 : {kaon, pion, soft}) {
        p4.Boost(0.98*charge, 0., 0.);
        addTrack(p4, (tracks->size() % 3 == 0) ? -charge : charge, true);
      }
    }
    TLorentzVector rejected(2., 0., 0., std::sqrt(4. + mp*mp));
    addTrack(rejected, 1, false);
    rejected.SetPxPyPzE(0.1, 0., 0., std::sqrt(0.01 + mp*mp));
    addTrack(rejected, -1, true);
    event.put(std::move(tracks));
    event.put(std::move(extras));
    event.put(std::move(hits));
  }
};

DEFINE_FWK_MODULE(DstAlcaTestTracks);
