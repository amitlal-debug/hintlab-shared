contract TokenTimelockVault {
    mapping(address => TimeLock) internal userLocks;

    struct TimeLock {
        uint unlockTimestamp;
        uint lockedAmount;
    }

    function releasableAmount(address _user) public view returns (uint256) {
        TimeLock storage lock = userLocks[_user];
        if (block.timestamp >= lock.unlockTimestamp) {
            return lock.lockedAmount;
        }
    }
}