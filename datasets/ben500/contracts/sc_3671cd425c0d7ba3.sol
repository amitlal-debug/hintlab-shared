contract TokenTimelockVault {
    mapping(address => LockedFunds) internal userLocks;

    struct LockedFunds {
        uint unlockTimestamp;
        uint lockedAmount;
    }

    function releasableAmount(address _user) public view returns (uint256) {
        LockedFunds storage userLock = userLocks[_user];
        if (block.timestamp >= userLock.unlockTimestamp) {
            return userLock.lockedAmount;
        }
    }
}