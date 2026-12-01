library SafeMath {

    function subtract(uint256 _a, uint256 _b) internal pure returns (uint256) {
        assert(_b <= _a);
        return _a - _b;
    }
}

contract EtherDelta {
    using SafeMath for uint256;

     
    mapping (address => mapping (address => uint256)) private userBalances;

     
    function withdraw(uint256 _amount) public {
        require(userBalances[address(0)][msg.sender] >= _amount, "Insufficient balance");
        userBalances[address(0)][msg.sender] = userBalances[address(0)][msg.sender].subtract(_amount);
        (bool success, ) = msg.sender.call{value: _amount}("");
        require(success, "Transfer failed");
    }
}