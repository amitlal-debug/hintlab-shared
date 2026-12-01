library SafeMath {
    function subtract(uint256 x, uint256 y) internal pure returns (uint256) {
        require(y <= x, "Subtraction underflow");
        return x - y;
    }

    function add(uint256 x, uint256 y) internal pure returns (uint256 result) {
        result = x + y;
        require(result >= x, "Addition overflow");
        return result;
    }
}

contract StandardToken {
    using SafeMath for uint256;
    mapping(address => uint256) private _balances;

     
    function transfer(address recipient, uint256 amount) public returns (bool) {
        _balances[msg.sender] = _balances[msg.sender].subtract(amount);
        _balances[recipient] = _balances[recipient].add(amount);
        return true;
    }
}