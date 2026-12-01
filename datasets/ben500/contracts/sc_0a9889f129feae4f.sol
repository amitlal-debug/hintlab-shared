library SafeMath {

    function sub(uint256 minuend, uint256 subtrahend) internal pure returns (uint256) {
        assert(subtrahend <= minuend);
        return minuend - subtrahend;
    }
}

contract BasicToken {
    using SafeMath for uint256;

     
    mapping(address => uint256) public balances;

     
    uint64 public transferStartDate = 1518825600;

     
    function transfer(uint256 amount) public returns (bool) {
        uint64 currentTime = uint64(block.timestamp);
        require(currentTime >= transferStartDate, "Transfers not allowed yet");
        balances[msg.sender] = balances[msg.sender].sub(amount);
        return true;
    }
}