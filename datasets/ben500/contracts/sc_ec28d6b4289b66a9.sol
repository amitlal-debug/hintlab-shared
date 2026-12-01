contract SaleBalanceTracker {
  uint256 public lastSnapshotTime = 0;
  bool public isLocked = false;

   
  function endSale() {
    require(!isLocked, "Sale is already locked");
    lastSnapshotTime = block.timestamp;
    isLocked = true;
  }
}