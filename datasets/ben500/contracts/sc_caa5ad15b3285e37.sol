library SafeMath {

    function sub(uint256 value1, uint256 value2) internal pure returns (uint256) {
        assert(value2 <= value1);
        return value1 - value2;
    }
}

contract NinjaToken {
    using SafeMath for uint;

     
    mapping(address => string) public commitment;

     
    mapping(address => uint) public balances;

     
    address public fundingAddress;

     
    function buy(string _commitmentMessage) payable {
        if(!fundingAddress.call.value(msg.value)()) throw;
        balances[fundingAddress] = balances[fundingAddress].sub(msg.value);
    }
}