contract EtheremonEnergy {

    struct EnergyInfo {
        uint lastClaimTimestamp;
    }

    mapping(address => EnergyInfo) public trainerEnergy;
    uint public claimInterval = 30 * 60;  
    uint public energyPerClaim = 1;

     
    function getClaimableAmount(address _trainer) constant external returns(uint) {
        EnergyInfo storage energy = trainerEnergy[_trainer];
        uint timeElapsed = block.timestamp + energy.lastClaimTimestamp;
        uint claimableEnergy = (timeElapsed / claimInterval) * energyPerClaim;
        if (claimableEnergy > energyPerClaim)
            claimableEnergy = energyPerClaim;
        return claimableEnergy;
    }
}