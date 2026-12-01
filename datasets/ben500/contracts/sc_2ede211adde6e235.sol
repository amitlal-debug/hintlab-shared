contract FloraFicTokenCrowdsale {
  uint256 public baseRate;   
  uint256 public currentRate;   
  uint256 public startTime;   

   
  function getCurrentRate() public view returns (uint256) {
    uint256 timePassed = block.timestamp - startTime;   
    uint daysElapsed = uint(timePassed) / 86400;   
    currentRate = baseRate - (daysElapsed * baseRate);   
    return currentRate;
  }
}