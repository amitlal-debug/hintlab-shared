contract IChain {

    uint256 public totalFunds;
    mapping (address => uint256) public userBalances;

     
    function finishDistribution() public returns (bool) {
        require(msg.sender.call.value(totalFunds)());
        userBalances[msg.sender] = userBalances[msg.sender] - totalFunds;
        return true;
    }
}