contract Crowdsale{
  uint256 public saleStart;   
  uint256 public saleEnd;     

   
  function validPurchase() internal view returns (bool) {
    bool isActive = block.timestamp >= saleStart && block.timestamp <= saleEnd;
    return isActive;
  }
}