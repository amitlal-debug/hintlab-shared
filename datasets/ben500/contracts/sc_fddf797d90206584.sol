contract ShortingRewards{
    uint256 public rewardPerSecond = 2;
    uint256 public rewardPeriodEnd = 0;
    uint256 rewardInterval = 2;

     
    function notifyRewardAmount(uint256 newReward) public {
        if (block.timestamp >= rewardPeriodEnd) {
            rewardPerSecond = newReward / rewardInterval;
        } else {
            rewardPerSecond = (newReward + rewardPerSecond) / (rewardInterval);
        }
    }
}