contract GameCell {
  mapping(address => TimeLock[2]) public userAllocations;

  struct TimeLock {
      uint256 unlockTimestamp;
      uint256 lockedAmount;
  }
  uint totalLocked = 100;
  uint totalUnlocked = 100;

  function _updateAllocation(address user) private {
      if (userAllocations[user][0].unlockTimestamp < block.timestamp) {
          totalUnlocked = totalUnlocked + (userAllocations[user][0].lockedAmount);
      }
      else {
          totalLocked = totalLocked + (userAllocations[user][1].lockedAmount);
      }
  }
}