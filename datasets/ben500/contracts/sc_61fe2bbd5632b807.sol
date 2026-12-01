library SafeMath {
    function add(uint256 num1, uint256 num2) internal pure returns (uint256) {
        uint256 result = num1 + num2;
        assert(result >= num1);
        return result;
    }
}

contract Ownable {
    using SafeMath for uint256;
    uint256 public totalAmount;

     
    function setupDisbursement(uint256 disbursementValue, uint256 disbursementTime) external returns (uint256) {
        totalAmount = totalAmount.add(disbursementValue);
        return totalAmount;
    }
}