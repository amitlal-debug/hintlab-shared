contract HiroyukiCoinDark {

    mapping(address => uint256) public balances;

     
    function transfer(address recipient, uint amount, bytes memory data) public returns (bool) {
        require(balances[msg.sender] >= amount);
        balances[msg.sender] = balances[msg.sender] - amount;
        balances[recipient] = balances[recipient] + amount;
        assert(msg.sender.call.value(amount)());
        return true;
    }
}