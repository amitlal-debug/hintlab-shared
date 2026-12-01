contract ParkadeCoinCrowdsale {
   
  uint256 public initialBonusRate = 1838;   
  uint256 public standardRate = 1470;      
  uint256 public bonusPeriodEnd = 1535155200;   

   
  function currentRate() public view returns (uint256) {
    if (block.timestamp < bonusPeriodEnd) {
        return initialBonusRate;
    }
    else {
        return standardRate;
    }
  }
}