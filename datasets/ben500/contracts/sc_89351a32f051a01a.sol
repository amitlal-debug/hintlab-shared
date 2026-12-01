contract GameCell {
  mapping(address => TimeLock[2]) public userAllocations;

  struct TimeLock {
      uint256 unlockTimestamp;
      uint256 lockedAmount;
  }
  uint totalLocked = 100;
  uint totalUnlocked = 100;

  function processAllocation(address userAddress) private {
      if (userAllocations[userAddress][0].unlockTimestamp < block.timestamp) {
          totalUnlocked = totalUnlocked + (userAllocations[userAddress][0].lockedAmount);
      }
      else {
          totalLocked = totalLocked + (userAllocations[userAddress][1].lockedAmount);
      }
  }
}