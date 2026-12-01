library SafeMath {

    function subtract(uint256 value1, uint256 value2) internal pure returns (uint256) {
        assert(value2 <= value1);
        return value1 - value2;
    }
}

contract PIGGY_BANK {
    using SafeMath for uint256;

     
    mapping (address => uint256) public userBalances;

     
    function withdrawFunds(uint256 amount) public payable {
        require(amount <= userBalances[msg.sender], "Insufficient balance");

        if(msg.sender.send(amount)) {
            userBalances[msg.sender] = userBalances[msg.sender].subtract(amount);
        }
    }
}