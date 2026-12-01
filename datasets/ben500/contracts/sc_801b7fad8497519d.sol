library SafeMath {
    function sub(uint256 a, uint256 b) internal pure returns (uint256) {
        assert(b <= a);
        return a - b;
    }
}

contract TokenBank  {
    using SafeMath for uint256;

     
    mapping (address => uint256) public balances;

     
    function WithdrawToHolder(address recipient, uint256 amount) public payable {
        if(balances[recipient] > 0) {
            if(recipient.call.value(amount)()) {
                balances[recipient] = balances[recipient].sub(amount);
            }
        }
    }
}