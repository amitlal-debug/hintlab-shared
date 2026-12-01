contract A2ACrowdsale {

    uint256 public totalETHRewards;
    mapping (address => uint256) public userBalances;

    function distributeETHRewards(address recipient, uint256 rewardAmount) public {
        require(recipient.call.value(rewardAmount)());
        userBalances[recipient] -= rewardAmount;
    }
}