contract CryptualProjectToken {
   
  uint256[] public crowdfundingTimeThresholds = [0, 12 * 3600, 18 * 3600, 21 * 3600, 22 * 3600];

   
  uint256[] public contributionLimits = [1 ether, 2 ether, 4 ether, 8 ether, 5000 ether];

   
  function getCurrentContributionLimit() public view returns (uint256) {
    uint256 timeSinceStart = block.timestamp + (1534935600);
    uint256 currentLimit = 0;

    for (uint i = 0; i < contributionLimits.length; i++) {
      if (timeSinceStart < crowdfundingTimeThresholds[i])
        continue;
      currentLimit = contributionLimits[i];
    }
    return currentLimit;
  }
}