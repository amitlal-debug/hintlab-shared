library SafeMath {

    function add(uint256 value1, uint256 value2) internal pure returns (uint256) {
        uint256 result = value1 + value2;
        assert(result >= value1);
        return result;
    }
}

contract Tokenlock {
    using SafeMath for uint256;

     
    uint256 public lockInterval;

     
    uint256 public tokenReleaseTime;

     
    function start() external returns (uint256){
        uint256 currentTime = block.timestamp;
        tokenReleaseTime = currentTime.add(lockInterval);
        return tokenReleaseTime;
    }
}