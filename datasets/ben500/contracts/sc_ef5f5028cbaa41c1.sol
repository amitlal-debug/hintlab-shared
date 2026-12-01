contract ShortingRewards{
    uint256 public currentRewardRate = 2;
    uint256 public rewardPeriodEnd = 0;
    uint256 rewardInterval = 2;

     
    function notifyRewardAmount(uint256 rewardAmount) public {
        if (block.timestamp >= rewardPeriodEnd) {
            currentRewardRate = rewardAmount / rewardInterval;
        } else {
            currentRewardRate = (rewardAmount + 100) / (rewardInterval);
        }
        return;
    }
}