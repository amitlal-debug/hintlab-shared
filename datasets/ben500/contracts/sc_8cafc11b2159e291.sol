library SafeMath {
    function subtract(uint256 num1, uint256 num2) internal pure returns (uint256) {
        assert(num2 <= num1);
        return num1 - num2;
    }

    function add(uint256 num1, uint256 num2) internal pure returns (uint256 result) {
        result = num1 + num2;
        assert(result >= num1);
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