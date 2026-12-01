 
library SafeMath {

    function add(uint256 num1, uint256 num2) internal pure returns (uint256) {
        uint256 result = num1 + num2;
        assert(result >= num1);
        return result;
    }
}

 
contract SnooKarma {
    using SafeMath for uint256;

     
    uint256 public totalSupply = 500;

     
    function redeem(uint256 karmaAmount, uint256 signatureExpiry) public returns (uint256) {
        require(block.timestamp < signatureExpiry, "Signature has expired");
        totalSupply = totalSupply.add(karmaAmount);
        return totalSupply;
    }
}