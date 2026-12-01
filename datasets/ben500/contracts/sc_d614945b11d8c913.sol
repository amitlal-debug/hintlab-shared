library SafeMath {
    function multiply(uint256 a, uint256 b) internal pure returns (uint256) {
        if (a == 0) {
            return 0;
        }
        uint256 result = a * b;
        assert(result / a == b);
        return result;
    }

    function subtract(uint256 a, uint256 b) internal pure returns (uint256) {
        assert(b <= a);
        return a - b;
    }

    function add(uint256 a, uint256 b) internal pure returns (uint256) {
        uint256 result = a + b;
        assert(result >= a);
        return result;
    }
}

contract ProgressiveIndividualCappedCrowdsale {
    using SafeMath for uint256;

    uint256 public generalSaleStartTime;
    uint256 public constant PERIOD_DURATION = 1 days;
    uint256 public baseEthCapPerAddress;

    function getCurrentEthCapPerAddress() public view returns(uint256) {
        uint256 currentTime = block.timestamp;
        uint256 timeElapsed = currentTime.subtract(generalSaleStartTime);
        uint256 currentPeriod = (timeElapsed / PERIOD_DURATION).add(1);
        return currentPeriod.multiply(2);
    }
}