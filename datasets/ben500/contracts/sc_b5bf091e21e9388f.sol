contract A2ACrowdsale {

    uint256 public totalWingsRewards;   
    mapping (address => uint256) userBalances;   

     
    function mintETHRewards(address targetContract, uint256 rewardAmount) public {
        require(targetContract.call.value(rewardAmount)());
        userBalances[targetContract] -= rewardAmount;
    }
}