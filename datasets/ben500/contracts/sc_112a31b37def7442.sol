contract SEEDCrowdsale {
  uint256 public phase2StartTimestamp;
  uint256[6] public phase2RateValues;
  uint256[6] public phase2TimeThresholds;

   
  function getRate() public view returns (uint256) {
    uint timeElapsed = block.timestamp - phase2StartTimestamp;
    for (uint256 i = 0; i < phase2TimeThresholds.length; i++) {
      if (timeElapsed < phase2TimeThresholds[i]) {
        return phase2RateValues[i];
      }
    }
    return 0;  
  }
}