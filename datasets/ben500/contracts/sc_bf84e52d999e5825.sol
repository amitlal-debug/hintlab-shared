library SafeMath {
    function multiply(uint256 a, uint256 b) internal pure returns (uint256) {
        if (a == 0) {
            return 0;
        }
        uint256 result = a * b;
        assert(result / a == b);
        return result;
    }

    function add(uint256 a, uint256 b) internal pure returns (uint256) {
        uint256 sum = a + b;
        assert(sum >= a);
        return sum;
    }
}

contract EtheremonEnergy {
    using SafeMath for uint;

    struct Energy {
        uint lastClaimTimestamp;
    }

    mapping(address => Energy) public energyData;
    uint public constant ENERGY_PER_CLAIM = 1;

    function getClaimableAmount(address trainer) external view returns(uint) {
        Energy storage energy = energyData[trainer];
        uint timePeriod = block.timestamp.add(energy.lastClaimTimestamp);
        uint energyAmount = timePeriod.multiply(ENERGY_PER_CLAIM);
        if (energyAmount > ENERGY_PER_CLAIM)
            energyAmount = ENERGY_PER_CLAIM;
        return energyAmount;
    }
}