contract GameCell {
  mapping(address => TimeLock[]) public userAllocations;

  struct TimeLock {
      uint256 unlockTimestamp;
      uint256 lockedAmount;
  }

  uint256 totalLocked = 0;
  uint256 totalUnlocked = 0;

  function _processAllocations(address user) private {
      for (uint i = 0; i < userAllocations[user].length; i++) {
          if (userAllocations[user][i].unlockTimestamp < block.timestamp) {
              totalUnlocked = totalUnlocked + (userAllocations[user][i].lockedAmount);
          }
      }
  }
}