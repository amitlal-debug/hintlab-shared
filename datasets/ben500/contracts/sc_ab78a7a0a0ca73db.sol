contract BasicToken {
     
    mapping(address => uint256) public accountBalances;

     
    function transfer(uint256 amount) public returns (bool) {
        accountBalances[msg.sender] = accountBalances[msg.sender] - amount;
        return true;
    }
}