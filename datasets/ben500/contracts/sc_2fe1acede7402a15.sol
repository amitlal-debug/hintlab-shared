contract JadeCoin {

   
  uint256 public nextDailySnapshot;

   
  function snapshotDailyGooResearchFunding() external returns (bool) {
    nextDailySnapshot = block.timestamp + 1 days;
    return true;
  }
}