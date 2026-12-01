contract InsightsNetwork1 {

   
  mapping (address => uint) public tokenUnlockTimestamps;

   
  function register(address holderAddress, uint tokenAmount) {
    uint nowTimestamp = block.timestamp;
    uint unlockTimestamp = nowTimestamp + 365 * 24 * 60 * 60;
    assert(unlockTimestamp > nowTimestamp);
    tokenUnlockTimestamps[holderAddress] = unlockTimestamp;
  }
}