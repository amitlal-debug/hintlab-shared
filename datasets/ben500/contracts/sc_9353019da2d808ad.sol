contract PartialBasic {
   
  uint256 public constant BASE_REWARD = 20000 ether;

   
  uint256 private constant PRECISION_FACTOR = 10**18;

   
  uint256 public totalNodes;

   
  uint256 private lastRewardTime;

   
  function rewardPerNode() public view returns (uint256) {
    uint256 elapsedDays = block.timestamp - (lastRewardTime) * (PRECISION_FACTOR) / (1 days);
    uint256 nodeReward = BASE_REWARD * (elapsedDays) / (PRECISION_FACTOR) / (totalNodes);
    return elapsedDays + (nodeReward);
  }
}