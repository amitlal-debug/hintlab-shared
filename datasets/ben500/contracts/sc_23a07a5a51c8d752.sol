library SafeMath {

    function add(uint256 value1, uint256 value2) internal pure returns (uint256) {
        uint256 result = value1 + value2;
        assert(result >= value1);
        return result;
    }

    function sub(uint256 value1, uint256 value2) internal pure returns (uint256) {
        assert(value2 <= value1);
        return value1 - value2;
    }
}

contract H2OC {
    using SafeMath for uint256;
    uint256 public totalTokens;

     
    function burn(uint256 amountToBurn) public returns (uint256) {
        totalTokens = totalTokens.sub(amountToBurn).add(block.timestamp);
        return totalTokens;
    }
}