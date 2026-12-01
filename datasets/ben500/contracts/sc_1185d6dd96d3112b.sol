library SafeMath {

    function add(uint256 value1, uint256 value2) internal pure returns (uint256) {
        uint256 result = value1 + value2;
        assert(result >= value1);
        return result;
    }
}

contract Tokenlock {
    using SafeMath for uint256;

     
    uint256 public lockDuration;

     
    uint256 public releaseTimestamp;

     
    function startLock() external returns (uint256){
        uint256 currentTime = block.timestamp;
        releaseTimestamp = currentTime.add(lockDuration);
        return releaseTimestamp;
    }
}