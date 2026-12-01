contract tokenHodl {
     
    mapping (address => uint256) public balances;

     
    function withdraw() public {
        uint256 amount = balances[msg.sender];
        balances[msg.sender] = 0;
        msg.sender.transfer(amount);
    }
}