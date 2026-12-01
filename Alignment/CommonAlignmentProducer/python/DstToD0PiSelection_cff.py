import FWCore.ParameterSet.Config as cms


def dstToD0PiCandidates(selector):
    """Build persistent candidates with the flat-track selector's cuts."""
    cuts = selector.ThreeBodyDecaySelector
    for switch in ("applyMassrangeFilter", "applyIntermediateMassrangeFilter",
                   "applyMassDifferenceFilter", "applyChargeFilter"):
        if not getattr(cuts, switch).value():
            raise ValueError("D* candidate production requires " + switch)

    parameters = {}
    for name in ("firstDaughterMass", "secondDaughterMass", "thirdDaughterMass",
                 "firstDaughterPtMin", "secondDaughterPtMin", "thirdDaughterPtMin",
                 "minIntermediateMass", "maxIntermediateMass",
                 "minMassDifference", "maxMassDifference", "charge", "useUnsignedCharge"):
        parameters[name] = getattr(cuts, name)
    parameters.update(minMass=cuts.minXMass, maxMass=cuts.maxXMass)
    return cms.EDProducer(
        "ThreeBodyDecayCandidateProducer",
        src=cms.InputTag("ALCARECOTkAlDstToD0Pi"),
        firstDaughterPdgId=cms.int32(321),
        secondDaughterPdgId=cms.int32(211),
        thirdDaughterPdgId=cms.int32(211),
        motherPdgId=cms.int32(413),
        requireHighPurity=cms.bool("highPurity" in selector.trackQualities),
        **parameters
    )


def synchronizeDstToD0PiSelection(process):
    """Call after changing selector cuts; update the existing scheduled module."""
    candidates = dstToD0PiCandidates(process.ALCARECOTkAlDstToD0Pi)
    target = process.ALCARECOTkAlDstToD0PiResonances
    for name, value in candidates.parameters_().items():
        setattr(target, name, value)
    return process
