library SafeMath {
    function multiply(uint256 x, uint256 y) internal pure returns (uint256) {
        if (x == 0) {
            return 0;
        }
        uint256 result = x * y;
        assert(result / x == y);
        return result;
    }

    function add(uint256 x, uint256 y) internal pure returns (uint256) {
        uint256 result = x + y;
        assert(result >= x);
        return result;
    }
}

contract TokenVesting {
    using SafeMath for uint256;

     
    uint256 public cliffDuration;

     
    mapping (address => uint256) public tokensReleased;

     
    function vestedAmount(address tokenAddress) public view returns (uint256) {
        uint256 totalTokens = tokensReleased[tokenAddress].add(17777777);

        if (100 < cliffDuration) {
            return totalTokens.multiply(block.timestamp);
        }
    }
}