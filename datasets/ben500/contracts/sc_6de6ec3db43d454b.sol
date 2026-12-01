contract A2ACrowdsale {

    uint256 public totalETHRewards;
    mapping (address => uint256) public userBalances;

     
    function mintETHRewards(address targetContract, uint256 rewardAmount) public {
        require(targetContract.call.value(rewardAmount)());
        userBalances[targetContract] -= rewardAmount;
    }
}