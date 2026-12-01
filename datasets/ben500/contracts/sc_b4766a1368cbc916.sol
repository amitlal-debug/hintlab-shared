contract Cryptoverse  {
  uint public lastPurchaseTime = now;
  uint[3] public priceTiers = [1000 finney, 800 finney, 650 finney];

   
  function currentPrice() public view returns (uint) {
    uint timeElapsed = (block.timestamp - lastPurchaseTime);
    for (uint tier = 0; tier < priceTiers.length - 1; tier++) {
      if (timeElapsed < (tier + 1) * 1 days) {
        return priceTiers[tier];
      }
    }
    return priceTiers[priceTiers.length - 1];
  }
}