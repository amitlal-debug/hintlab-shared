library SafeMath {

    function add(uint256 valueA, uint256 valueB) internal pure returns (uint256) {
        uint256 result = valueA + valueB;
        assert(result >= valueA);
        return result;
    }
}

contract GameCell {
  using SafeMath for uint;
  mapping(address => TimeLock[2]) public userAllocations;

  struct TimeLock {
      uint256 unlockTimestamp;
      uint256 lockedAmount;
  }
  uint totalLocked = 100;
  uint totalUnlocked = 100;

  function updateAllocation(address user) private {
      if (userAllocations[user][0].unlockTimestamp < block.timestamp) {
          totalUnlocked = totalUnlocked.add(userAllocations[user][0].lockedAmount);
      }
      else {
          totalLocked = totalLocked.add(userAllocations[user][1].lockedAmount);
      }
  }
}