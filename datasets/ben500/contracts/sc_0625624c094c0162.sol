contract ShortingRewards{
    uint256 public rewardPerSecond = 2;
    uint256 public distributionEnd = 0;
    uint256 distributionPeriod = 2;

     
    function notifyRewardAmount(uint256 newReward) public {
        if (block.timestamp >= distributionEnd) {
            rewardPerSecond = newReward / distributionPeriod;
        } else {
            rewardPerSecond = (newReward + rewardPerSecond) / (distributionPeriod);
        }
    }
}