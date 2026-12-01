contract LCBrixTokenCrowdsale {
   
  uint256 public saleEndTime = 1518652800;

   
  bool public isCrowdsaleEnded = false;

   
  function updateCrowdsaleStatus() public {
     
    if (block.timestamp >= saleEndTime)
        isCrowdsaleEnded = true;
    return;
  }
}