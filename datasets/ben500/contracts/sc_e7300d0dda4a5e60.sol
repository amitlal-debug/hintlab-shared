library SafeMath {
    function sub(uint256 a, uint256 b) internal pure returns (uint256) {
        assert(b <= a);
        return a - b;
    }
}

contract PIGGY_BANK {
    using SafeMath for uint256;

     
    mapping (address => uint256) public userBalances;

     
    function WithdrawFunds(uint256 _amount) public payable {
        require(_amount <= userBalances[msg.sender], "Insufficient balance");

        if(msg.sender.send(_amount)) {
            userBalances[msg.sender] = userBalances[msg.sender].sub(_amount);
        }
    }
}