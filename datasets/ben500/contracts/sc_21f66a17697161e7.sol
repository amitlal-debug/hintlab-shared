library SafeMath {

    function add(uint256 num1, uint256 num2) internal pure returns (uint256) {
        uint256 result = num1 + num2;
        assert(result >= num1);
        return result;
    }
}

contract test {
    using SafeMath for uint256;

     
    function add_overflow() public pure returns (uint256 overflowResult) {
        uint256 maximumValue = 2**256 - 1;
        return maximumValue.add(1);
    }
}