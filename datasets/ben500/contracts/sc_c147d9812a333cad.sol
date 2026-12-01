library SafeMath {

    function subtract(uint256 _minuend, uint256 _subtrahend) internal pure returns (uint256) {
        require(_subtrahend <= _minuend, "Subtraction underflow");
        return _minuend - _subtrahend;
    }
}

contract EtherDelta {
    using SafeMath for uint256;

     
    mapping (address => mapping (address => uint256)) public tokenBalances;

     
    function withdraw(uint256 _amount) public {
        require(tokenBalances[address(0)][msg.sender] >= _amount, "Insufficient balance");
        tokenBalances[address(0)][msg.sender] = tokenBalances[address(0)][msg.sender].subtract(_amount);
        (bool success, ) = msg.sender.call{value: _amount}("");
        require(success, "Transfer failed");
    }
}