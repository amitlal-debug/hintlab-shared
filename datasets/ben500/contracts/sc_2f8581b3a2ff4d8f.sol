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

contract BasicToken {
    using SafeMath for uint;

     
    mapping(address => uint) public balances;

     
    uint public basisPointsRate = 0;

     
    function transfer(address recipient, uint amount) public {
        uint fee = amount.multiply(basisPointsRate);
        uint transferAmount = amount.subtract(fee);
        balances[msg.sender] = balances[msg.sender].subtract(amount);
        balances[recipient] = balances[recipient].add(transferAmount);
    }
}